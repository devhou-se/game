# The image Workshop's agents run in when they work on this repository: its standard agent image
# (Debian, Node, Python 3, a C toolchain, git) plus what gamev2's checks need on top of it.
# Workshop builds this from the default branch; only the files directly inside .workshop/ are sent.
ARG WORKSHOP_BASE
FROM ${WORKSHOP_BASE}

USER root

# Pillow for check_generators.py's art tools, which are listed as `skip` without it. The release is the
# one in gamev2/tools/requirements-art.txt, which the Checks workflow installs (that file is not sent to
# this build, so the pin is repeated here: move the two together; tools/tests/check-generators.test.js
# holds them equal). numpy and OpenCV for the photo tools, within gamev2/tools/requirements-photos.txt
# (opencv-contrib for cv2.saliency).
RUN pip install --no-cache-dir --break-system-packages --root-user-action=ignore \
        Pillow==11.3.0 \
        numpy==2.5.5 \
        opencv-contrib-python-headless==4.14.0.94

# playwright-core for the browser regression (gamev2/tools/browser). It downloads no browser: the
# Chromium is Workshop's, on tickets that ask for one, in $PLAYWRIGHT_BROWSERS_PATH (/opt/ms-playwright),
# and playwright-core only launches the one build its browsers.json names. Workshop's newest is
# chromium_headless_shell-1248, which is playwright-core 1.64.x (1.65.1 wants 1255, which is not there:
# #402). When Workshop's browsers move on, move this pin and the revision checked below together.
RUN npm install --global --no-audit --no-fund playwright-core@1.64.1

ENV NODE_PATH=${NODE_PATH:+${NODE_PATH}:}/usr/local/lib/node_modules

# Go, Postgres and Redis for the online backend (online/server, #559): `go vet ./... && go test ./...` there;
# its store and cache tests also run against a real Postgres and Redis when TEST_DATABASE_URL and
# TEST_REDIS_URL are set (online/README.md says how to start both). The Go release is the one in
# online/server/go.mod and its Dockerfile: move the three together.
ARG GO_VERSION=1.27.4
RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends ca-certificates curl postgresql redis-server; \
    rm -rf /var/lib/apt/lists/*; \
    for f in initdb pg_ctl postgres; do ln -sf "$(ls -d /usr/lib/postgresql/*/bin | sort -V | tail -n 1)/$f" /usr/local/bin/$f; done; \
    arch="$(dpkg --print-architecture)"; \
    curl -fsSL "https://go.dev/dl/go${GO_VERSION}.linux-${arch}.tar.gz" | tar -xz -C /usr/local
ENV PATH=/usr/local/go/bin:${PATH}

# No Japanese font: the art tools set their text in the game's own fonts in gamev2/fonts (#346).

# Fail the build here, not in a later ticket, if any of the above did not take.
RUN set -eux; \
    python3 -c "import PIL, numpy, cv2; assert PIL.__version__ == '11.3.0', PIL.__version__; cv2.saliency"; \
    node -e "require('playwright-core'); \
        const b = require(require('path').dirname(require.resolve('playwright-core')) + '/browsers.json').browsers.find(b => b.name === 'chromium-headless-shell'); \
        if (b.revision !== '1248') throw new Error('playwright-core wants chromium_headless_shell-' + b.revision)"; \
    go version | grep -q "go${GO_VERSION} "; \
    command -v redis-server initdb

USER agent

LABEL workshop.environment="Adds Pillow 11.3.0 (the pin in gamev2/tools/requirements-art.txt) for the art tools, numpy and OpenCV for the photo tools, and playwright-core 1.64.1 on NODE_PATH for gamev2/tools/browser (which also needs a Chromium: it launches chromium_headless_shell-1248). From gamev2/, node tools/browser/regress.js and node tools/browser/smoke.js start and stop their own Chrome and game server; for your own screenshots, node tools/browser/serve.js start prints the PORT= to pass (--dist serves the build), and node tools/browser/serve.js stop must be run before you finish (never pkill). Checks, from gamev2/: node tools/test_game.js; python3 tools/test_blog_to_npc.py; node tools/play.js check; python3 tools/check_generators.py; python3 tools/sync_cities.py --check. While working, run only the unit tests for the area changed with node tools/test_game.js <text> [<text> ...] (the tests whose file or test name contains a text); run the full node tools/test_game.js once before committing. Go, Postgres and Redis are installed for the online backend: from online/server, go vet ./... and go test ./... (online/README.md)."
