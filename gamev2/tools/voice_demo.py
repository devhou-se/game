#!/usr/bin/env python3
"""voice_demo.py — hear an ElevenLabs voice speak real NPC lines before the
game is voiced for real.

It takes one dated NPC state's dialogue from config.json (by default Bailey's
last day of the 2025 trip, at Tokyo on 2025-11-18), speaks every line with the
voice you give it in each model you name, and writes the clips plus a small
page, index.html, that plays them side by side:

    ELEVENLABS_API_KEY=... python3 tools/voice_demo.py --voice <voice id>
    open ../voice-demo/index.html

By default it makes three takes of the same lines: eleven_v4 (the model the
pipeline now uses), eleven_multilingual_v2 (the one it used before) and
eleven_v4 again with a few audio tags such as [laughing], which only v4
understands. --dry-run prints what would be spoken and how many characters
ElevenLabs would bill, and makes no call.

Nothing here touches config.json or assets/voice, and the output goes to
voice-demo/ at the repository root, outside gamev2/, so the deploy never
publishes it (it is in .gitignore). The key comes only from the environment.
"""
import argparse
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post_voice  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, '..', 'config.json')
OUT = os.path.join(HERE, '..', '..', 'voice-demo')

DEFAULT_NPC = 'Bailey'
DEFAULT_DATE = '2025-11-18'
DEFAULT_MODELS = ['eleven_v4', 'eleven_multilingual_v2']

# The default lines again, with v4 audio tags. Tags are spoken as direction,
# not read out; the dialogue box would have to hide them if the game used them.
TAGGED = {
    (DEFAULT_NPC, DEFAULT_DATE): [
        "Three weeks, zero lines of code, and somehow more fun than last year. "
        "[laughing] Unemployment really is my creative peak.",
        "Yashuk and Dylan actually did devhouse work while I just vibed. "
        "[sigh] The game remains a beautiful pipe dream.",
        "[excited] New city rankings: Fukuoka's ramen and no-rush pace took the top spot, "
        "[playful] sorry Tokyo, sorry Osaka.",
        "[warm] Bye for now. See you at devhouse 3, wherever that ends up being.",
    ],
}


def dated_lines(cfg, npc, date):
    """The dialogue of `npc`'s state on `date`, wherever they are that day."""
    found = []

    def walk(node):
        if isinstance(node, dict):
            if node.get('name') == npc and isinstance(node.get('states'), dict):
                state = node['states'].get(date)
                if isinstance(state, dict) and state.get('dialogue'):
                    found.append(state['dialogue'])
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(cfg)
    return found[0] if found else None


def takes(npc, date, lines, models, tags):
    """[(label, model, lines)] — one take per model, plus the tagged v4 take."""
    out = [(model, model, lines) for model in models]
    tagged = TAGGED.get((npc, date))
    if tags and tagged:
        out.append(('eleven_v4 + audio tags', 'eleven_v4', tagged))
    return out


def page(npc, date, voice, rows):
    """index.html: one row per line, one player per take."""
    head = ''.join(f'<th>{html.escape(label)}</th>' for label, _, _ in rows)
    body = []
    for i in range(len(rows[0][2])):
        cells = []
        for label, _, lines in rows:
            src = f'{slug(label)}/{i}.mp3'
            cells.append(f'<td><div class="line">{html.escape(lines[i])}</div>'
                         f'<audio controls preload="none" src="{src}"></audio></td>')
        body.append('<tr>' + ''.join(cells) + '</tr>')
    return f"""<!doctype html>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Voice demo: {html.escape(npc)}, {date}</title>
<style>
 body {{ font: 15px/1.4 system-ui, sans-serif; margin: 1.5em; }}
 table {{ border-collapse: collapse; width: 100%; }}
 th, td {{ border: 1px solid #ccc; padding: .6em; vertical-align: top; }}
 audio {{ width: 100%; margin-top: .4em; }}
 .line {{ min-height: 3em; }}
 @media (max-width: 700px) {{ table, tr, td, th {{ display: block; }} thead {{ display: none; }} }}
</style>
<h1>{html.escape(npc)} on {date}</h1>
<p>Voice <code>{html.escape(voice)}</code>. Each row is one line of the in-game dialogue, spoken by each model.</p>
<table><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>
"""


def slug(label):
    return ''.join(c if c.isalnum() or c in '-_' else '-' for c in label).strip('-')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--voice', default=None,
                    help='ElevenLabs voice id (default: $ELEVENLABS_VOICE_<NPC>)')
    ap.add_argument('--npc', default=DEFAULT_NPC)
    ap.add_argument('--date', default=DEFAULT_DATE)
    ap.add_argument('--models', default=','.join(DEFAULT_MODELS),
                    help='comma-separated model ids, one take each')
    ap.add_argument('--no-tags', action='store_true', help='skip the v4 take with audio tags')
    ap.add_argument('--out', default=OUT)
    ap.add_argument('--dry-run', action='store_true', help='print the lines and the bill; no API call')
    args = ap.parse_args(argv)

    with open(CONFIG) as f:
        cfg = json.load(f)
    lines = dated_lines(cfg, args.npc, args.date)
    if not lines:
        sys.exit(f'no dialogue for {args.npc} on {args.date} in config.json')

    voice = args.voice or post_voice.elevenlabs_voice(args.npc)
    rows = takes(args.npc, args.date, lines, [m for m in args.models.split(',') if m], not args.no_tags)
    total = 0
    for label, model, take in rows:
        chars = sum(len(line) for line in take)
        total += chars
        print(f'{label}: {len(take)} lines, {chars} characters')
    print(f'total: {total} characters billed by ElevenLabs')
    if args.dry_run:
        for i, line in enumerate(lines):
            print(f'  {i}: {line}')
        return 0

    api_key = os.environ.get('ELEVENLABS_API_KEY')
    if not api_key or not voice:
        sys.exit('set ELEVENLABS_API_KEY in the environment and pass --voice <voice id> '
                 f'(or set ELEVENLABS_VOICE_{args.npc.upper()})')

    for label, model, take in rows:
        dest = os.path.join(args.out, slug(label))
        os.makedirs(dest, exist_ok=True)
        for i, line in enumerate(take):
            try:
                data = post_voice.synthesize(line, voice, api_key, model)
            except Exception as e:
                detail = ''
                if hasattr(e, 'read'):
                    try:
                        detail = ' ' + e.read(300).decode('utf-8', 'replace')
                    except Exception:
                        pass
                sys.exit(f'{label} line {i}: {type(e).__name__}: {e}{detail}')
            with open(os.path.join(dest, f'{i}.mp3'), 'wb') as f:
                f.write(data)
            print(f'  {label} {i}.mp3 ({len(data) // 1024} KB)')
    with open(os.path.join(args.out, 'index.html'), 'w') as f:
        f.write(page(args.npc, args.date, voice, rows))
    print(f'open {os.path.relpath(os.path.join(args.out, "index.html"))}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
