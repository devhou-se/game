# 420: one committed command to start and stop the shared Chrome and the game server

Commit the implementation as `gamev2: ... (#420)`. Paths below are under `gamev2/` unless they start with `.`.

## Context

`tools/browser/browser.js` connects to one shared headless Chrome at `ws://127.0.0.1:9333/pw` and loads the
game from `http://127.0.0.1:$PORT/`, but nothing in the repository starts either. Every agent writes its own
`server.cjs`, hits the same three problems (`launchServer` listens on IPv6 without `host`; the installed
`playwright-core` may ask for a Chromium build that is not there; `pkill -f` kills the shell that runs it,
exit 144), and some leave the servers running, which holds a Workshop container for up to an hour.

Outcome: `node tools/browser/serve.js start [--dist]` and `node tools/browser/serve.js stop`; `regress.js`
and `smoke.js` start and stop their own servers when `PORT` is not set; the docs and the image label say so.
Which regression checks pass is not this ticket (#408).

## Approach

One new file, `tools/browser/serve.js`, with no dependency at load time (like `limits.js`, so the unit tests
and `browser.js` can require it; `playwright-core` is required inside the functions that need it).

- **Chrome** runs in a detached node process (`serve.js --chrome-daemon`, internal) that calls
  `chromium.launchServer` and stays alive. It answers its parent over an IPC channel with the browser's pid
  or the launch error, so a missing browser is reported at once in playwright's own words, not as a timeout.
- **The game** is served by `python3 -m http.server <free port> --bind 127.0.0.1`, detached, with `cwd` the
  folder served: the same server every run so far has used, so the bytes and headers the regression sees do
  not change with this ticket.
- **Nothing started may hold the caller's stdout or stderr** (the daemon writes to a log file, python to
  nothing): a child that keeps the pipe open hangs the agent's command and `spawnSync` in the tests.
- **State** is one JSON file in the system temp directory, changed only under a lock, written by rename.
- **Stopping is by saved pid, and only a pid that is still ours.** Before any signal the pid's command line
  (`/proc/<pid>/cmdline`, else `ps -p <pid> -o args=`) must contain that process's marker. The temp file
  outlives a reboot on a Mac, so a saved pid can belong to something else by then; and a zombie (a container
  with no init) has an empty command line, so it counts as gone, which `kill(pid, 0)` gets wrong.
- **The Chrome is shared between checkouts on one machine** (agents working by hand each have a worktree), so
  servers are a list keyed by the folder served, `stop` stops this checkout's servers, and Chrome goes when no
  server is left. In a Workshop container that is everything.
- **`regress.js` and `smoke.js` with no `PORT` run themselves again as a child** with `PORT` set, between a
  start and a stop of what that start started. Their own code, exit paths and time limits stay as they are
  (`regress.js` exits from four places), and the servers are stopped however the child ends.

Not chosen: a static server written in node (one runtime, exact port, but it changes what serves the game
while #408 is open); reading `PORT` lazily in `browser.js` and cleaning up inside `regress.js` (every
`process.exit` would need it, and an exit handler cannot wait).

## Changes

### `tools/browser/serve.js` (new)

Header comment: usage, what each command does, the two environment variables, "never `pkill`".

Exports (everything the CLI uses, so the tests can call the pure parts):

| Name | What |
|---|---|
| `address(env = process.env)` | `{ host: '127.0.0.1', port: Number(env.CHROME_PORT) \|\| 9333, wsPath: '/pw', ws: 'ws://127.0.0.1:<port>/pw' }` |
| `launchOptions(env, executablePath)` | what `launchServer` is given: `{ host, port, wsPath, headless: true }` from `address(env)`, plus `executablePath` only when one is passed |
| `fallbackChromium(dir, wanted)` | see "Which Chromium" |
| `files(env)` | `{ state, lock: state + '.lock', log: state + '.log' }`; `state` is `env.SERVE_STATE` or `path.join(os.tmpdir(), 'gamev2-browser-serve-<port>.json')` |
| `readState(env)` | `{ chrome: null, servers: [] }` when the file is missing or unreadable |
| `ours(pid, marker)` | is `pid` running with `marker` in its command line |
| `start({ dist, env, log })` | async; `{ port, root, started: { chrome: bool, server: bool } }` |
| `stop({ only, env, log })` | async; the list of what it stopped; never throws because nothing ran |
| `rerunWithServers(script, args = process.argv.slice(2))` | async; see below |
| `GV2`, `DIST` | `path.resolve(__dirname, '..', '..')` and `path.resolve(GV2, '..', 'dist')` |

Markers: `--chrome-daemon` (the daemon), `http.server` (python), `--remote-debugging-pipe` (the Chromium
playwright launches).

```js
function cmdline(pid) {
    if (!Number.isInteger(pid) || pid <= 1) return '';
    try { return fs.readFileSync(`/proc/${pid}/cmdline`, 'utf8').replace(/\0/g, ' ').trim(); } catch (e) { /* gone, or no /proc */ }
    if (fs.existsSync('/proc/self/cmdline')) return '';
    const ps = spawnSync('ps', ['-p', String(pid), '-o', 'args='], { encoding: 'utf8' });
    return ps.status === 0 ? ps.stdout.trim() : '';
}
const ours = (pid, marker) => cmdline(pid).includes(marker);
// SIGTERM, up to 5 s for it to go, then SIGKILL and 2 s more; false (and no signal) for a pid that is not ours
async function end(pid, marker) { ... }
```

**Lock**: `fs.mkdirSync(files.lock)`; on `EEXIST` wait 200 ms and try again, and take over a lock whose mtime
is more than 120 s old (longer than any start). `start` and `stop` hold it from reading the state to the last
write, and release it in `finally`.

**`start`** (under the lock; `log` gets the `serve: ...` lines, the CLI passes `console.error`):

1. Root is `GV2`, or `DIST` with `dist`. No `index.html` there: throw (`no build in ../dist: run node
   tools/build_dist.js first` for the build).
2. Read the state; drop servers and a Chrome whose pids are not `ours`.
3. Chrome. `require('playwright-core')` (throw `playwright-core is not where node can find it: set NODE_PATH
   (tools/browser/README.md)` if it fails). It is answering if `chromium.connect(ws, { timeout: 3000 })`
   resolves (then `browser.close()`, which only disconnects). Answering: reuse it, whoever started it; one
   this file did not start is never in the state, so never stopped. Not answering: `end()` a Chrome still in
   the state, then spawn the daemon:

   ```js
   const out = fs.openSync(files.log, 'w');
   const child = spawn(process.execPath, [__filename, '--chrome-daemon'],
       { detached: true, stdio: ['ignore', out, out, 'ipc'], env });
   // first of: message { browserPid, executablePath } | message { error } | 'exit' | 30 s
   child.disconnect(); child.unref(); fs.closeSync(out);
   ```

   On an error, an exit or the timeout: `end(child.pid, ...)` if needed and throw
   `could not start Chrome: <message, whitespace squeezed, 600 chars> (log: <files.log>)`. On success set
   `state.chrome = { pid, browserPid, ws, executablePath }` and **write the state now**.
4. Game server. The state's entry for this root is reused if `GET http://127.0.0.1:<port>/index.html` is 200
   (node `http.get`, 2 s); an entry that does not answer is `end()`ed and dropped. Otherwise, up to three
   times: take a free port (`net` server on `127.0.0.1:0`, read the port, close), spawn
   `python3 -m http.server <port> --bind 127.0.0.1` with `{ cwd: root, detached: true, stdio: 'ignore' }`,
   `unref()`, and poll the GET every 100 ms for 10 s, giving up at once if the child exits or errors
   (`ENOENT`: `python3 not found`). Push `{ root, pid, port }` and write the state.
5. If step 4 throws, stop what this call started (the Chrome of step 3), write or remove the state, rethrow.

**The daemon** (`--chrome-daemon`): `launchServer(launchOptions(env, fallback && fallback.executablePath))`;
on success `process.send({ browserPid: server.process().pid, executablePath }, () => process.disconnect())`
and `server.on('close', () => process.exit(0))`; on failure send `{ error: e.message }` and exit 1. No
signal handlers of its own: playwright's default `handleSIGTERM` closes the browser and exits.

**Which Chromium**: `wanted` is the `chromium-headless-shell` revision in the `browsers.json` beside
`require.resolve('playwright-core')` (the Dockerfile's lookup; `null` if it cannot be read). `dir` is
`env.PLAYWRIGHT_BROWSERS_PATH`, else the part of `chromium.executablePath()` before `/chromium-<n>/`.
`fallbackChromium(dir, wanted)` lists `dir` for `chromium_headless_shell-<n>`, newest first by number, and in
each looks one folder down for a file named `chrome-headless-shell` (today's layout:
`chrome-headless-shell-linux64/`, `-linux-arm64/`, `-mac-arm64/`) or `headless_shell` (the old `chrome-linux/`).
It returns `null` when the `wanted` build is there (playwright launches it itself) or when there is none (or
no `dir`): playwright's own error then says what to install. Otherwise `{ revision, executablePath }` of the
newest, and the daemon writes `playwright-core wants chromium_headless_shell-<wanted>, using <revision>` to
its log. No extra Chrome arguments: playwright 1.64 passes `--enable-unsafe-swiftshader` itself.

**`stop`** (under the lock): read the state, drop what is not `ours`. Servers to stop: with `only` (from
`rerunWithServers`) the one for `only.root` if `only.server`; without, those whose root is `GV2` or `DIST`.
`end()` each. Then Chrome, if the state has one, no server is left in the state, and (`only` is not given or
`only.chrome`): `end(pid, '--chrome-daemon')`, then give `browserPid` 3 s to go and `SIGKILL` it if it is
still `ours(browserPid, '--remote-debugging-pipe')`. Remove the state file if nothing is left in it (else
write it and log `serve: Chrome left running for <roots>`). Nothing to stop logs `serve: nothing was running`.

**CLI** (`require.main === module`):

- `start [--dist]`: stdout is exactly `PORT=<port>`; stderr says what happened
  (`serve: Chrome started (pid N) at ws://127.0.0.1:9333/pw` or `... already answering at ...`;
  `serve: gamev2/ served on port N (pid M)` or `... already served on port N`;
  `serve: stop both with: node tools/browser/serve.js stop`). Failure: the message on stderr, exit 1.
- `stop`: one stderr line per thing stopped (`serve: stopped the game server on port N (pid M)`,
  `serve: stopped Chrome (pid N)`), exit 0 also when nothing ran.
- `--chrome-daemon`: the daemon. Anything else: usage on stderr, exit 2.

Set `process.exitCode`; do not call `process.exit` after printing.

**`rerunWithServers(script, args)`**: `await start({ log: console.error })` (rejects if it cannot; nothing is
left running then); spawn `process.execPath [script, ...args]` with `stdio: 'inherit'` and `PORT` added to the
environment; pass `SIGINT`, `SIGTERM` and `SIGHUP` on to the child; on the child's `exit`,
`await stop({ only: { ...started, root }, log: console.error })` and `process.exit(code === null ? 1 : code)`.

### `tools/browser/browser.js`

`const { address } = require('./serve');` and `chromium.connect(address().ws)`: the address is written once.
`PORT || 8123` stays for other scripts.

### `tools/browser/regress.js`

First line of the header: `// node regress.js   (or PORT=<port> node regress.js against servers already running)`,
and a sentence that with no `PORT` it starts the shared Chrome and a server for `gamev2/` through `serve.js`
and stops what it started. After the `LIMITS` block (a bad `REGRESS_TIME_SCALE` still fails at once, with
nothing started) and before `require('./browser')`:

```js
// no PORT: start the shared Chrome and the game server, run this file again with the PORT, stop what was started
if (!process.env.PORT) {
    require('./serve').rerunWithServers(__filename).catch((e) => {
        console.log(`FAIL harness ${String(e && e.message || e).replace(/\s+/g, ' ').slice(0, 600)}`);
        console.log('0/1 checks passed');
        process.exit(1);
    });
    return;
}
```

Nothing else in the file changes.

### `tools/browser/smoke.js`

Header: `// node smoke.js ['?notitle=1&nointro=1'] [shot.png]   (PORT=<port> to use servers already running)`.
The same block before `require('./browser')`, its catch `console.log('FAILED', e.message); process.exit(1);`.

### `tools/browser/README.md`

Replace the "Running it" bullets (down to, not including, "### A slow machine") with:

- Needs: `playwright-core` where node finds it (`NODE_PATH=<dir>/node_modules`; the Workshop image has it), a
  Chromium playwright can launch, `python3`. Neither is vendored. Commands are from `gamev2/`.
- `node tools/browser/regress.js` and `node tools/browser/smoke.js` with no `PORT` start the shared Chrome
  and a server for `gamev2/`, run, and stop what they started, also when they fail. One such run at a time:
  the first to finish stops what the second is using.
- For your own screenshots and play-throughs, or several runs: `node tools/browser/serve.js start` (prints
  `PORT=<port>`; again reuses what runs and prints the same), then `PORT=<port> node tools/browser/smoke.js
  '?notitle=1&nointro=1&tod=night' shot.png`, `PORT=<port> node tools/browser/regress.js`, or a script of your
  own that requires `./browser`; with `PORT` set nothing is started or stopped. **Before you finish:
  `node tools/browser/serve.js stop`**, every time; it is safe when nothing runs.
- What `start` starts: ONE shared headless Chrome, a playwright `launchServer` on `127.0.0.1:9333` at `/pw`
  (`host` is given: without it the server listens on IPv6 and `browser.js` cannot connect), each `open()` its
  own isolated context (keep the present sentence on why not a Chrome per script); and
  `python3 -m http.server` on a free port. If the Chromium build `playwright-core` asks for is not under
  `$PLAYWRIGHT_BROWSERS_PATH`, the newest `chromium_headless_shell-*` there is launched. Pids and the port are
  in `gamev2-browser-serve-9333.json` in the system temp directory; Chrome's output is in the `.log` beside it.
- `stop` stops by those pids, and only a pid that is still that process. Never `pkill -f <name>`: the pattern
  matches the shell running it (exit 144). A Chrome that another checkout's server is still using is left.
- The build: `node tools/build_dist.js`, then `node tools/browser/serve.js start --dist` and its `PORT` (keep
  the present text on when to do this and `window.GAME_BUILD`).
- `CHROME_PORT` moves the Chrome off 9333 and `SERVE_STATE` moves the state file (the unit test uses both).
- Keep the `smoke.js` and `$SHOTS` bullets. In "A slow machine", the example may drop `PORT=8000`.

### `CLAUDE.md` (gamev2)

The "A change the player can see" bullet becomes: run `node tools/browser/regress.js`; it starts and stops
its own Chrome and server (`tools/browser/README.md`). For your own screenshots and play-throughs,
`node tools/browser/serve.js start` (prints the `PORT=` to pass), and `node tools/browser/serve.js stop`
before you finish. Keep its sentence on updating an assertion strictly.

### `docs/working-on-issues.md`

- Section 4, the browser-regression bullet: `node tools/browser/regress.js` starts and stops its own Chrome
  and server; against the build, `node tools/build_dist.js`, `node tools/browser/serve.js start --dist`,
  `PORT=<printed> node tools/browser/regress.js`, `node tools/browser/serve.js stop`.
- Section 5, the "Drive the real game" bullet: start the shared Chrome and the game server with
  `node tools/browser/serve.js start` and pass the `PORT=` it prints to your scripts; do not write your own
  server script. New bullet after "No console or page errors": run `node tools/browser/serve.js stop` before
  you finish (under Workshop, before you return your result: a server left running holds the container), and
  never stop a server with `pkill -f`.

Section 3 (`python3 -m http.server 8000` to play in your own browser) stays.

### `.workshop/Dockerfile`

Only the label, which stays the last line and one line (`check-generators.test.js` holds that). After
"(which also needs a Chromium: it launches chromium_headless_shell-1248)" add, with no `"` or `$` in it:
`From gamev2/, node tools/browser/regress.js and node tools/browser/smoke.js start and stop their own Chrome
and game server; for your own screenshots, node tools/browser/serve.js start prints the PORT= to pass
(--dist serves the build), and node tools/browser/serve.js stop must be run before you finish (never pkill).`

### `tools/tests/browser-regress.test.js`

In the `regress()` helper add `PORT: '8123'` to `base`: those tests are about a run against servers already
there, and with the stub nothing listens anyway.

### `tools/tests/browser-serve.test.js` (new)

See Tests.

## Data and interfaces

State file, `os.tmpdir()/gamev2-browser-serve-9333.json`:

```json
{ "chrome": { "pid": 4242, "browserPid": 4249, "ws": "ws://127.0.0.1:9333/pw", "executablePath": null },
  "servers": [ { "root": "/work/repo/gamev2", "pid": 4250, "port": 43121 } ] }
```

Environment: `CHROME_PORT` (default 9333; read by `serve.js`, and so by `browser.js`), `SERVE_STATE` (the
state file's path). `PORT`, `SHOTS`, `REGRESS_TIME_SCALE`, `NODE_PATH` and `PLAYWRIGHT_BROWSERS_PATH` as now.
No game, config or hosting change.

## Tests

`tools/tests/browser-serve.test.js`, all synchronous (`spawnSync`), every spawned command given
`SERVE_STATE` in a fresh temp folder, a `CHROME_PORT` that is free (ask a `node -e` one-liner that listens on
port 0), and `NODE_PATH` pointing at a stub `playwright-core` written into that folder; each test stops and
removes its folder in `finally`. The working stub:

```js
const net = require('net'), fs = require('fs');
module.exports = { chromium: {
    executablePath: () => '',
    connect: (ws) => new Promise((ok, no) => { const u = new URL(ws); const s = net.connect(+u.port, u.hostname, () => { s.destroy(); ok({ close: async () => {} }); }); s.on('error', no); }),
    launchServer: async (o) => {
        fs.writeFileSync(process.env.STUB_LAUNCHED, JSON.stringify(o));
        const srv = net.createServer((c) => c.destroy());
        await new Promise((ok, no) => { srv.on('error', no); srv.listen(o.port, o.host, ok); });
        return { process: () => ({ pid: process.pid }), wsEndpoint: () => '', close: async () => srv.close(), on: () => {} };
    },
} };
```

1. **The address**: `address({})` is `127.0.0.1`, 9333, `/pw`, `ws://127.0.0.1:9333/pw`; `launchOptions({})`
   is exactly `{ host: '127.0.0.1', port: 9333, wsPath: '/pw', headless: true }`, and with a path it adds
   `executablePath`; `browser.js` requires `./serve`, connects to `address().ws` and has no `9333` in it.
2. **Which Chromium**: a temp folder with `chromium_headless_shell-999/chrome-linux/headless_shell`,
   `chromium_headless_shell-1248/chrome-headless-shell-linux64/chrome-headless-shell`, `chromium-1300/` and
   `ffmpeg-1011/`: `fallbackChromium(dir, '1248')` is `null`; `(dir, '1255')` is revision `1248` and its file
   (by number, not by string); a folder with no headless shell, a missing folder and `null` give `null`.
3. **Stop with nothing running, twice**: `serve.js stop` exits 0 both times and leaves no state file.
4. **Stop never signals a pid that is not its own**: write a state whose Chrome `pid`, `browserPid` and one
   server `pid` (root `GV2`) are all `process.pid` (the test runner); `serve.js stop` exits 0, removes the
   file, and the runner is still running to assert it.
5. **Start, start again, stop** (stub Chrome, real `python3 -m http.server`): `start` exits 0 with stdout
   `PORT=<n>\n`; the stub was given exactly `launchOptions` for the test's port; the state has a Chrome and
   one server `{ root: GV2, pid, port: n }`, both `ours`; `GET /index.html` on `n` is 200 (a `node -e`
   one-liner). A second `start` prints the same port and the state's pids are unchanged. `stop` exits 0, the
   state file is gone and neither pid is `ours`; `stop` again exits 0.
6. **`regress.js` with no `PORT` stops its servers when the run fails**: run it with the working stub and no
   `PORT`: status 1, stdout has `FAIL desktop-profile` (the stub browser has no `newContext`) and ends
   `N/N checks passed` as now, stderr names a server started and stopped and a Chrome started and stopped, the
   state file is gone and the pids in those lines are not `ours`.
7. **`regress.js` with no `PORT` and no Chrome to start** (a stub whose `launchServer` throws
   `stub: no Chromium` and whose `connect` throws): stdout is `FAIL harness could not start Chrome: stub: no
   Chromium ...` then `0/1 checks passed`, status 1, no state file. And with `REGRESS_TIME_SCALE=0.5` and no
   `PORT` the output is the two lines of the existing bad-scale test, with nothing on stderr from `serve`.
8. **`smoke.js`** (text): the `rerunWithServers` block comes before `require('./browser')`, as in `regress.js`.

Run, from `gamev2/`: `node tools/test_game.js` (and `--reverse` once), then the other four checks, which this
does not touch (`python3 tools/test_blog_to_npc.py`, `node tools/play.js check`,
`python3 tools/check_generators.py`, `python3 tools/sync_cities.py --check`).

In the browser image (the ticket has `workshop/needs:browser`), the "done when" by hand, in this order:

1. `node tools/browser/serve.js start`, then `PORT=<printed> node tools/browser/smoke.js` prints `no errors`.
   `start` again prints the same port. `ps -eo pid,args` shows one daemon, one Chromium, one `http.server`.
2. `node tools/browser/serve.js stop`; `ps -eo pid,args` shows no `--chrome-daemon`, headless shell or
   `http.server` (a `<defunct>` line is a zombie, not a process: say so if one is there), and the state file
   is gone. `stop` again exits 0.
3. `node tools/browser/smoke.js` with no `PORT` passes, and `ps` is clean after.
4. `REGRESS_TIME_SCALE=4 node tools/browser/regress.js` with no `PORT`, once: it starts, runs and stops its
   own, and `ps` is clean after. Its checks failing for #408's reasons is not this ticket; report the count.
5. `node tools/build_dist.js`, `node tools/browser/serve.js start --dist`, `PORT=<printed>
   node tools/browser/smoke.js` prints `no errors`, and `curl -s http://127.0.0.1:<printed>/` is the built
   page (one game script, not the list); then `stop`.
6. If the image's `playwright-core` already finds its build, prove the fallback once by pointing
   `PLAYWRIGHT_BROWSERS_PATH` at a folder holding a copy (or symlink) of the installed build under a lower
   revision number, `start`, read the `using <revision>` line in the log, `smoke.js`, `stop`.

Finish with `node tools/browser/serve.js stop`.

## Risks and open questions

- **Not run here**: this design was written in a container with no Chromium. To confirm in the browser
  image: playwright closes Chromium when the daemon gets `SIGTERM` (the `browserPid` step is the net if not);
  the headless shell's folder under `$PLAYWRIGHT_BROWSERS_PATH` is one of the two names above; the stub's
  shape is enough for `start`.
- A run killed with `SIGKILL` (a command timeout) leaves its servers; the next `start` reuses them and `stop`
  ends them. There is no expiry: an agent that never runs `stop` still holds its container. A daemon that
  ends itself after some idle time would close that, but nothing here can see whether Chrome is in use;
  left for the owner to ask for.
- Two no-`PORT` runs at once: the one that started the servers stops them under the other. The README says
  to `start` first for that.
- macOS: `python3` may be a shim; it is expected to `exec` and keep its pid. If the saved pid is not the
  server, `stop` will not signal it and says nothing was running; check once on a Mac by hand.
- A container with no init keeps stopped daemons as zombies until it ends; they hold no port and no memory.
- The image label changes only when Workshop rebuilds the image from `master`.
