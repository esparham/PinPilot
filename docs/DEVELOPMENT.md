# PinPilot development

## Repository layout

- `backend/` contains the FastAPI and Socket.IO service, SQLite schema, workflow
  engine, and Python tests. `backend/plugins/` contains device and source plugins.
- `frontend/` contains the Nuxt control panel. Shared API and live state live in
  `app/composables/usePinpilot.ts`, and translations live in `i18n/locales/`.
- `deploy/` contains the source installer, Debian package builder, systemd
  service, and Pi development helper. The package workflow lives under
  `.github/workflows/`. See [Architecture](ARCHITECTURE.md) for runtime and
  API details.

## Develop locally

Before committing a user-facing change, update the affected [Help chapters](../frontend/app/help/en/README.md) to match the final behavior. Refresh screenshots where the documented screens changed and include the Help updates in the same commit. See the [pre-commit Help workflow](../AGENTS.md#update-help-before-committing).

Use Python 3.10+ with `venv` and pip, Node.js 22.22+ with npm, and Bash.
Install Mosquitto if you want the backend launcher to start a local broker.
If pip needs to build native dependencies on Linux, install Python development
headers, a C/C++ toolchain, and SWIG, as the [Linux installer](../deploy/install.sh)
does. Install the app dependencies from the repository root.

```sh
python3 -m venv .venv
.venv/bin/python backend/install_requirements.py
npm --prefix frontend ci
```

The setup script discovers bundled plugin dependencies from their own
`requirements.txt` files. Plugins installed through PinPilot have their
requirements installed into a separate package environment automatically.

Run each launcher from the repository root in its own terminal.

```sh
./dev-backend.sh
./dev-frontend.sh
```

The backend uses simulated GPIO, reloads on code changes, and enables the
trusted Node.js and Python script runtimes. The launcher reuses a local broker
or starts Mosquitto on `127.0.0.1:1883` by default. Set `PINPILOT_MQTT_HOST`
for an existing broker. The frontend reloads as you edit it and proxies API
and Socket.IO requests to the backend on port 8000. `NUXT_DEV_BACKEND_URL`
can point it at another backend.

For a fresh workspace with MQTT disabled, use this command in place of `./dev-backend.sh`.
For an existing workspace, you can disable it in **Settings → Workflow MQTT**.
The trusted script runtimes stay disabled unless you enable them explicitly.

```sh
env -u PINPILOT_MQTT_HOST PINPILOT_GPIO_MODE=mock .venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload --reload-dir backend --reload-include '*.sql'
```

Open `http://localhost:3000`. The first visit goes to the one-time admin setup
page. Sessions use HttpOnly, SameSite=Lax signed cookies. Passwords are
PBKDF2-hashed. To use HTTPS behind a TLS reverse proxy, set
`PINPILOT_COOKIE_SECURE=1` and set `PINPILOT_CORS_ORIGINS` to the UI origin.

Switch between English and German under Settings → Appearance. PinPilot
remembers the choice in your browser.

### Local configuration

Local development works with the launcher defaults. To override them, copy
[`.env.example`](../.env.example) to `.env` from the repository root and uncomment
the settings you need.

```sh
cp .env.example .env
```

Load the file from the repository root in each terminal before starting the
backend or frontend. The launchers read your process environment, so repeat
this step in each new terminal where you need the overrides.

```sh
set -a
. ./.env
set +a
```

Git ignores `.env`. Keep real keys and broker credentials there or in the
service environment. The backend creates its SQLite database on first run and
generates a signing key on demand. An external broker and provider credentials
are needed only for their integrations.

| Setting | Default and use |
| --- | --- |
| `PINPILOT_DB_PATH` | `backend/data/pinpilot.db`. Set an absolute path for independent state. |
| `PINPILOT_SECRET_FILE`, `PINPILOT_SECRET_KEY` | `backend/data/secret.key`. Set the file path alongside a custom database to keep their backups together. A nonempty `PINPILOT_SECRET_KEY` overrides the file. |
| `PINPILOT_PLUGIN_DIR` | `plugins/` beside the database. Holds installed v2 packages. |
| `PINPILOT_GPIO_MODE`, `PINPILOT_BOARD_MODEL` | The dev launcher defaults to `mock`. The service defaults to `auto`, which tries GPIO Zero's installed factory and falls back to mock GPIO if unavailable. Use `real` to require GPIO access and `PINPILOT_BOARD_MODEL` to override hardware autodetection. A saved board selection takes precedence. |
| `PINPILOT_WEB_SETUP`, `PINPILOT_COOKIE_SECURE`, `PINPILOT_CORS_ORIGINS` | Web setup defaults to enabled in development and disabled in the installed unit. Use `PINPILOT_COOKIE_SECURE=1` behind HTTPS and set allowed origins as a comma-separated list. |
| `PINPILOT_MQTT_HOST`, `PINPILOT_MQTT_PORT`, `PINPILOT_MQTT_TLS`, `PINPILOT_MQTT_USERNAME`, `PINPILOT_MQTT_PASSWORD` | Broker connection settings. See [Connect an MQTT broker](INSTALL.md#connect-an-mqtt-broker). |
| `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_NODE_SCRIPT_DIR`, `PINPILOT_PYTHON_SCRIPT_DIR` | Opt into trusted scripts with `1`. The dev launcher enables both by default. Script working directories default to `script-node/` and `script-python/` beside the database. |
| `PINPILOT_LOG_LEVEL` | `INFO`. Controls Python logging. |
| `UVICORN_SSL_CERTFILE`, `UVICORN_SSL_KEYFILE` | Unset (HTTP). Set both to absolute PEM certificate-chain and private-key paths to serve HTTPS directly. See [Serve the app over HTTPS](INSTALL.md#serve-the-app-over-https). |
| `NUXT_DEV_BACKEND_URL`, `PINPILOT_REPOSITORY_URL` | Override the Nuxt dev proxy target or set the optional About-page source link at dev start or build time. |

To recover a development account, run from the repository root with the same
`PINPILOT_DB_PATH` as the backend:

```sh
.venv/bin/python -m backend.cli admin list
.venv/bin/python -m backend.cli admin reset-password
```

## Run tests and build

From the root, run the backend suite in a subshell with disposable state and
mock GPIO. Some integration fixtures bind local sockets, so allow loopback
connections. Run the standalone response-mapping checks after unittest discovery.

Plugin-specific behavior suites are maintained in the
[PinPilot-Plugins source repository](https://github.com/esparham/PinPilot-Plugins#test-before-pushing).
From that checkout, run `python -m tests <package-folder>` for one plugin or
`python -m tests` for all plugins. Set `PINPILOT_HOST` to the PinPilot checkout
you want to test when it is outside the default sibling location.

```sh
(
  set -e
  pinpilot_test_state=$(mktemp -d)
  trap 'rm -rf -- "$pinpilot_test_state"' EXIT
  export PINPILOT_GPIO_MODE=mock
  export PINPILOT_DB_PATH="$pinpilot_test_state/pinpilot.db"
  export PINPILOT_SECRET_FILE="$pinpilot_test_state/secret.key"
  export PINPILOT_SECRET_KEY=test-only
  export PINPILOT_PLUGIN_DIR="$pinpilot_test_state/plugins"
  unset PINPILOT_MQTT_HOST
  .venv/bin/python -m unittest discover
  .venv/bin/python -m backend.tests.plugins.test_response_map
)
```

```sh
npm --prefix frontend run build
```

In development, Nuxt discovers bundled Vue panels through plugin manifests, including plugins added while the dev server is running, and rebuilds their assets under `frontend/public/plugin-ui/v1/panels/`. It watches panel sources and reloads the dashboard after a rebuild. The production dashboard serves the generated assets, so source edits need a new frontend build there.

The build generates `frontend/.output/public/`, including the versioned assets for the [plugin UI SDK](plugin-protocol-v2.md#vue-panels-and-shared-controls). With the dev frontend stopped,
restart the backend and open `http://127.0.0.1:8000` to exercise the generated
UI on the same origin as the API. Browser checks live in `frontend/test/` and require Playwright. The frontend build also checks the generated plugin UI SDK. There is no standalone lint or type-check script.

## Test on a Raspberry Pi

To use the Raspberry Pi controls under **Settings → Board** from a development
checkout on the Pi, install the standalone helper and run the backend in real
GPIO mode:

```sh
sudo sh deploy/install-pi-interfaces-dev.sh
PINPILOT_GPIO_MODE=real ./dev-backend.sh
```

The helper grants access only to the local account that invoked sudo. If the
backend is already running in real GPIO mode, refresh the settings after
installing the helper.

From the Mac checkout, run the automated backend suite on the Pi over SSH.
Replace `pi.local` with your SSH alias or `user@hostname` if needed.

```sh
bash deploy/pi-dev.sh test pi.local
```

The command syncs changed backend files, including uncommitted changes, into
`~/pinpilot-dev/backend`. It reuses a Pi-side Python environment and installs
dependencies on the first run and when the backend or bundled plugin
requirements change. The suite runs on the Pi with simulated GPIO and disposable
state. The Pi needs `rsync`, Python 3.11 or newer with `venv`, and the build
tools used by the Linux installer.

For physical GPIO and browser workflow tests, run these in two terminals on the
Mac:

```sh
bash deploy/pi-dev.sh serve pi.local
```

```sh
cd frontend
npm ci   # First run or after the lockfile changes
NUXT_DEV_BACKEND_URL=http://127.0.0.1:8001 npm run dev
```

Open `http://localhost:3000`. The frontend reloads as you edit it. After editing
the backend, run `bash deploy/pi-dev.sh sync pi.local` in another terminal.
Python and bundled plugin changes trigger a reload. The SSH login user needs
access to the GPIO, I²C, or SPI devices being tested. If the installed service
owns the same hardware, stop it before testing and restart it afterward.

The development server keeps its workflows, account, and plugins in
`~/pinpilot-dev/state` on the Pi. Create a test account in the browser on the
first visit.

## Package builds and releases

Every push to `main`, including a merged pull request, builds `armhf` and
`arm64` packages on GitHub-hosted runners. Download both test builds from the
workflow run's **Artifacts** section. Their `0~git...` versions include the run
and commit and sort below stable releases, so an APT upgrade can take a test
installation to stable.

After merging a release, tag the chosen commit with `vMAJOR.MINOR.PATCH` and
push the tag. Use a patch bump for fixes, a minor bump for compatible features,
and a major bump for breaking changes. The workflow uses the tag for the
Debian package and the version shown in the dashboard. Each release gets a
new tag and package version.

```sh
git switch main
git pull --ff-only
git tag -a v0.2.0 -m 'PinPilot 0.2.0'
git push origin v0.2.0
```

Tags publish both `.deb` files to GitHub Releases. Re-running a tag build uploads missing assets and keeps previously uploaded packages. After publication, the
**Publish APT repository** workflow collects packages from published `vMAJOR.MINOR.PATCH` releases, including
releases marked as prereleases on GitHub, and deploys the signed repository
to GitHub Pages.

To enable publishing for the first time, select **GitHub Actions** in
**Settings → Pages → Build and deployment → Source**. In the `github-pages`
environment, allow deployments from `main` and the release tag pattern
`v*.*.*`. [GitHub Pages setup](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

Generate a dedicated OpenPGP signing key in a private keyring. Keep a secure
backup so future publications can use the same key.

```sh
apt_keyring="$HOME/.pinpilot-apt-signing"
mkdir -m 0700 "$apt_keyring"
gpg --homedir "$apt_keyring" --batch --pinentry-mode loopback --passphrase '' \
  --quick-generate-key 'PinPilot APT Archive' ed25519 sign 0
gpg --homedir "$apt_keyring" --armor --export-secret-keys 'PinPilot APT Archive' |
  gh secret set PINPILOT_APT_SIGNING_KEY --env github-pages --repo esparham/PinPilot
```

After the workflow is on `main`, manually run **Publish APT repository** from
the Actions tab once to publish existing release packages. GitHub Pages is
free for public repositories and limits the published site to 1 GB.
[GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
