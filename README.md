# PinPilot

Self-hosted hardware automation for Raspberry Pi and Linux. PinPilot runs as a
FastAPI/Socket.IO service and serves its Nuxt control panel from the same host.

Open **Help** in PinPilot or read the [complete guide](frontend/app/help/en/README.md) for setup, workspace tutorials, and plugin development.

## Repository layout

- `backend/` contains the FastAPI and Socket.IO service, SQLite schema, workflow
  engine, and Python tests. `backend/plugins/` contains device and source plugins.
- `frontend/` contains the Nuxt control panel. Shared API and live state live in
  `app/composables/usePinpilot.ts`, and translations live in `i18n/locales/`.
- `deploy/` contains the source installer, Debian package builder, systemd
  service, and Pi development helper. The package workflow lives under
  `.github/workflows/`. See [Architecture](docs/ARCHITECTURE.md) for runtime and
  API details.

## Develop locally

Before committing a user-facing change, update the affected [Help chapters](frontend/app/help/en/README.md) to match the final behavior. Refresh screenshots where the documented screens changed and include the Help updates in the same commit. See the [pre-commit Help workflow](AGENTS.md#update-help-before-committing).

Use Python 3.10+ with `venv` and pip, Node.js 22.22+ with npm, and Bash.
Install Mosquitto if you want the backend launcher to start a local broker.
If pip needs to build native dependencies on Linux, install Python development
headers, a C/C++ toolchain, and SWIG, as the [Linux installer](deploy/install.sh)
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

For development with MQTT disabled, use this command in place of `./dev-backend.sh`.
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
[`.env.example`](.env.example) to `.env` from the repository root and uncomment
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
| `PINPILOT_MQTT_HOST`, `PINPILOT_MQTT_PORT`, `PINPILOT_MQTT_TLS`, `PINPILOT_MQTT_USERNAME`, `PINPILOT_MQTT_PASSWORD` | Broker connection settings. See [Connect an MQTT broker](#connect-an-mqtt-broker). |
| `PINPILOT_ENABLE_NODE_SCRIPTS`, `PINPILOT_ENABLE_PYTHON_SCRIPTS`, `PINPILOT_NODE_SCRIPT_DIR`, `PINPILOT_PYTHON_SCRIPT_DIR` | Opt into trusted scripts with `1`. The dev launcher enables both by default. Script working directories default to `script-node/` and `script-python/` beside the database. |
| `PINPILOT_LOG_LEVEL` | `INFO`. Controls Python logging. |
| `UVICORN_SSL_CERTFILE`, `UVICORN_SSL_KEYFILE` | Unset (HTTP). Set both to absolute PEM certificate-chain and private-key paths to serve HTTPS directly. See [Serve the app over HTTPS](#serve-the-app-over-https). |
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

The build generates `frontend/.output/public/`, including the versioned assets for the [plugin UI SDK](docs/plugin-protocol-v2.md#vue-panels-and-shared-controls). With the dev frontend stopped,
restart the backend and open `http://127.0.0.1:8000` to exercise the generated
UI on the same origin as the API. The frontend currently has no automated test
suite, standalone type-check, or lint script. The backend also has no configured
standalone linter or type checker.

## Test on a Raspberry Pi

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

## Current device and automation support

The control panel includes a selectable/detected board profile and BCM-to-
physical-header map. The current GPIO driver catalog supports LEDs, RGB LEDs,
buttons, relay modules, active buzzers,
servos, custom I²C register reads/writes, and custom SPI transfers. Digital
pin ownership is exclusive. The I²C custom driver requires BCM2/3, and the SPI
driver uses the standard SPI0 MOSI/MISO/SCLK/CE0 route; unsupported pin/bus
choices are rejected. Sensors publish live Socket.IO state. Button and PIR
events can start workflows that drive outputs or send webhooks.

Install optional packages from **Plugins → Marketplace**.

- Hardware includes PIR, DHT11/DHT22, HC-SR04, Servo (position and angle), buzzer, infrared receiver,
  LCD1602, LED bar graph, LED board, seven-segment display, light sensor,
  MPU6050, addressable LEDs, RC522, relay, rotary encoder and potentiometer.
- Hardware interfaces include L293D, MCP3008, PCA9685 and ULN2003. For a single
  MCP3008 channel, connect the built-in **Analog input** to CH0–CH7.
- Data sources include Bluetooth LE, Email Client, FTP, Network Monitor,
  Serial / USB, SSH and Telegram Bot.

After upgrading from a version that bundled these plugins, install the matching
packages and restart PinPilot to reload saved devices. The old single-channel
MCP3008 and standalone DC motor driver have no automatic migration.

The backend reads the [official release catalog](https://github.com/esparham/PinPilot-Plugins/releases/latest)
on demand, caches it for 15 minutes and verifies the signature and package
checksums. Use **Refresh** to fetch it sooner. **Updates** lists newer compatible
versions. Disconnect affected devices before confirming an update. Plugins run
as the service account. Installation may download Python dependencies from PyPI.

**Plugins → Installed** also accepts trusted `.pinpilot.zip` files. Select a
plugin to see its setup options, actions, workflow triggers, and outputs.
Select a configured device in the dialog to see its resolved capabilities.
Configure individual devices in **Hardware** or **Data sources**.
Packages declare device contracts in `plugin.json` and can
include custom browser panels. The plugin directory defaults to
`plugins/` beside the database. Plugins run with the PinPilot service account's
permissions, so install only source you trust.
Peripheral-specific displays, analog sensors, cameras, and other hardware need
their own driver; analog sensors generally require an ADC because Raspberry Pi
GPIO is digital.
The official [Raspberry Pi hardware documentation](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html)
lists the board pin functions and electrical limits.

## Generate text with AI in a workflow

Save an API key in **Settings → Credentials**, then add **AI generation** from
**Sources** or the automation action picker. Choose OpenAI, Anthropic, Google
Gemini, OpenRouter, or a local OpenAI-compatible provider, and enter the model
ID. For Ollama on the PinPilot host, use `http://127.0.0.1:11434/v1` and an
installed model ID. A local server can run without a key.

Enter a default prompt to preview the source. In an automation, use **Generate
with AI** to set or bind a prompt and optionally pass data from earlier steps
as JSON context. Later steps can bind to **Generated text**, **Parsed JSON**
when the entire answer is valid JSON, or **Model**. Previews and workflow tests
send real requests to the configured provider.

Saved credentials also work as bearer tokens, Basic authentication passwords,
and API keys in **HTTP request** sources, and as bearer tokens in **Send
webhook** steps. Replacing a secret in Settings updates all its references.
Credential values are encrypted using a key derived from the PinPilot secret
key. Keep that key with your database backup. Project exports carry credential
references, so select destination credentials when moving to another host.

## Run inline scripts

Add **Script** from **Sources** or the automation action picker. Define
`function run(input)` in JavaScript or `def run(input)` in Python. The
function receives the fixed or bound JSON value in the step's **Script input**.
An empty input or a standalone preview passes JSON `null` (`None` in Python).
Each key in the returned object or dictionary becomes an output for the run.

Keep `run(input)` in the **Main** tab. Use **+** in the tab bar to add up to
10 helper files. Each runtime has its own helper files.

- QuickJS runs `.js` helpers in the displayed order in the same scope as the
  main script. Call their functions directly. The combined code can contain
  up to 20,000 characters.
- Node.js supports relative imports such as `import { parse } from './helpers.mjs'`.
  Use `.mjs` for ES modules or `.cjs` for CommonJS.
- Python imports `.py` helpers by module name, for example
  `from helpers import parse`.

The default QuickJS runtime executes sandboxed JavaScript. Choose **Node.js**
in the same editor to use `require()`, `import`, Node APIs, and asynchronous
`run(input)` functions. Enable it on the host with
`PINPILOT_ENABLE_NODE_SCRIPTS=1` in the backend environment. For systemd,
add the setting through `sudo systemctl edit pinpilot` and restart the service.

```ini
[Service]
Environment=PINPILOT_ENABLE_NODE_SCRIPTS=1
```

Node.js scripts run with the service account's filesystem and network access.
Use this mode for code and packages you trust. Install dependencies in the
Node script directory beside the database, `/var/lib/pinpilot/script-node`
for the default service installation. Set `PINPILOT_NODE_SCRIPT_DIR` to use
another writable directory.

```sh
sudo install -d -o pinpilot -g pinpilot -m 0700 /var/lib/pinpilot/script-node
sudo -u pinpilot npm install --prefix /var/lib/pinpilot/script-node <package>
```

Choose **Python (trusted code)** to run a Python script. Set
`PINPILOT_ENABLE_PYTHON_SCRIPTS=1` in the backend environment. On systemd,
add `Environment=PINPILOT_ENABLE_PYTHON_SCRIPTS=1` under `[Service]` in the
service override and restart PinPilot.

```python
from statistics import mean

def run(input):
    numbers = input["numbers"]
    return {"average": mean(numbers), "count": len(numbers)}
```

Python runs in a separate process under the service account, with access
to its files and network. Use it for code and packages you trust. Install
any third-party packages in the Python environment used to run PinPilot.
Relative file paths resolve from the `script-python` directory beside the
database by default. Set `PINPILOT_PYTHON_SCRIPT_DIR` to change it.

Use **Settings → Diagnostics** or the status beside the runtime picker to
check availability. The installer leaves both trusted runtimes disabled.
Enable the flags you need in the systemd drop-in, which survives reinstalling
PinPilot. For manual deployments, set the same variables in the backend
process environment.

Workflow runs include bounded Node.js and Python console output in the
corresponding step. Keep credentials out of `print()` and `console.log()`.

## Automate and diagnose

- Use **Schedule** for fixed intervals in seconds, minutes, or hours, or for
  a daily, weekly, or monthly run at a local time in an IANA timezone. Monthly
  schedules skip months that lack the selected day. PinPilot skips
  occurrences during downtime and skips nonexistent local times in spring.
  It runs once for repeated local times in autumn.
- Use **Output history** to record output values from hardware and data sources.
  Periodic recording defaults to 60 seconds per port and supports intervals
  from 1 to 3,600 seconds. Published outputs record each new reading, such as a
  completed HTTP response or a successful file write. Samples are retained for
  seven days. A workflow can also record a numeric sample. Threshold triggers
  evaluate live readings and support a minimum duration and a reset threshold.
- In **Run History**, replay a failed step with recorded inputs and fixtures
  without invoking device actions. Restore a previous published revision
  while keeping the current draft and pause state.
- Under **Settings → Project transfer**, export device and workflow
  configuration. Review the file before sharing it, especially inline code
  and free-form text. On import, remap devices or pins and re-enter credentials
  as needed. Published workflows arrive paused.
- **Diagnostics → Backend logs** keeps up to 5,000 redacted entries from the
  last seven days in the PinPilot database. The logs survive service restarts.
  Use **Load older logs** to see earlier retained entries. For service output
  when the UI is unavailable, use `sudo journalctl -u pinpilot -n 50 --no-pager`.

## Store records in SQLite

Add **SQLite Database** in **Data Sources** and choose a storage key such as
`sensor-readings`. Sources with the same key share a database. Open the source
to browse a collection, filter by record ID or a top-level JSON field, or add,
edit and delete records. Use a new collection name when inserting its first
record. Each record has an ID, a version and creation and update timestamps.

In **Automations**, select the database source and add **Insert record**.
Bind **JSON value** to an earlier step's output. **Query records** returns rows
and a next cursor for pagination. **Update record** and **Delete record** take
a collection and record ID. Supply the record version to reject a write after
another change. Draft tests roll back each database write independently.

**Create backup** makes a consistent SQLite snapshot. Use a **Schedule** trigger
with **Create database backup** for recurring snapshots. PinPilot retains the
seven newest snapshots per storage key and saves the current database before a
restore. The database lives at `databases/<storage-key>/records.sqlite3`
beside `PINPILOT_DB_PATH`, with snapshots in that database's `backups/`
directory. Copy completed snapshots to another host for recovery from disk
loss. Project transfer carries the source configuration. To move records to
another installation, create or import a source with the same storage key.
Copy the snapshot into its `backups/` directory, preserving the filename
and making it readable by the PinPilot service. Reopen the source and choose
**Restore** next to that snapshot.

## Use webhooks in Automations

Choose **Webhook received** as the trigger, add workflow steps, and publish.
Open the trigger and choose **Webhook connection** for the URL. Select **Show token**. Send an HTTP POST with
the `X-PinPilot-Token` header and a JSON object. Its fields become the trigger
payload. A successful run returns HTTP 204. Paused workflows reject requests.
In the workflow result viewer, select **Webhook received** to inspect the
request. Add **Show result** to display the payload or another step output
when the run finishes. In **Edit trigger sample**, choose
**Use latest webhook request** to use that payload in draft tests.

Choose **Send webhook** as an action to POST to a fixed HTTP or HTTPS URL.
The body and headers can use earlier step outputs. A non-2xx destination
response fails the action and appears in run history. Workflow tests also
send requests.

## Connect an MQTT broker

PinPilot connects to one MQTT 5 broker. On a systemd install, set
`PINPILOT_MQTT_HOST` in the service drop-in and restart. Set
`PINPILOT_MQTT_TLS=1` for TLS with the system trust store. The default port is
1883 for TCP or 8883 for TLS. Override it with `PINPILOT_MQTT_PORT` if needed.
For authentication, provide `PINPILOT_MQTT_USERNAME` and
`PINPILOT_MQTT_PASSWORD` in the service environment.

Check broker connection status in **Diagnostics**. Choose **MQTT message
received** as a workflow trigger or **Publish MQTT message** as an action,
using exact topic names. Incoming messages expose the topic, text, parsed JSON
when available, and retained flag. To receive retained messages, opt in on
the trigger. PinPilot ignores messages published by its own connection.

## Install as a Linux service

### Install with APT on Debian 13 or Raspberry Pi OS Trixie

PinPilot publishes packages for `arm64` and `armhf` (ARMv7 and newer).
If you previously installed from source, follow the migration steps below first.

Add the PinPilot repository and its signing key once.

```sh
sudo install -d -m 0755 /etc/apt/keyrings
curl -fsSL https://esparham.github.io/PinPilot/pinpilot-archive-keyring.asc |
  sudo tee /etc/apt/keyrings/pinpilot.asc >/dev/null
sudo chmod 0644 /etc/apt/keyrings/pinpilot.asc

sudo tee /etc/apt/sources.list.d/pinpilot.sources >/dev/null <<'EOF'
Types: deb
URIs: https://esparham.github.io/PinPilot/
Suites: trixie
Components: main
Architectures: arm64 armhf
Signed-By: /etc/apt/keyrings/pinpilot.asc
EOF

sudo apt update
sudo apt install pinpilot
```

List published versions and install a specific one by its package version.

```sh
apt-cache madison pinpilot
sudo apt install pinpilot=0.2.0
```

Use `sudo apt install --allow-downgrades pinpilot=0.2.0` if you explicitly
want to replace a newer installed version. To keep the installed version across
upgrades, run `sudo apt-mark hold pinpilot`. Run
`sudo apt-mark unhold pinpilot` to resume upgrades.

#### Install a standalone package

Check your architecture with `dpkg --print-architecture` and download the
matching package from [GitHub Releases](https://github.com/esparham/PinPilot/releases).

To build it locally, use a Trixie host with the same architecture as the target,
Node.js 22.22+ with npm, and these Debian packages:

```sh
sudo apt install python3-dev python3-venv python3-pip build-essential swig rsync
./deploy/build-deb.sh 0.2.0
```

For a local `armhf` build, also install `cargo libffi-dev libssl-dev pkg-config`
in case Python dependencies need to compile from source. You can pass a built
`frontend/.output/public` directory as the second argument to reuse the static
dashboard from another machine.

Copy the package to the target, then install it with APT. The example uses
the `arm64` build for a 64-bit Raspberry Pi. The dashboard and Python libraries
are included, and APT starts and enables the systemd service. Install `nodejs`
and `npm` separately if you enable Node.js scripts and need npm packages.

```sh
sudo apt install ./pinpilot_0.2.0_arm64.deb
```

Upgrade by installing a `.deb` with a higher version using the same command.
`sudo apt remove pinpilot` stops the service and removes the packaged files.
The database, session key, and plugins stay under `/var/lib/pinpilot` after
removal or purge.

If you previously ran `deploy/install.sh`, run these commands before installing
the package. The package uses the existing `/var/lib/pinpilot` state and
systemd drop-ins. If a drop-in references `/opt/pinpilot`, update it for
`/usr/lib/pinpilot` before starting the packaged service.

```sh
sudo systemctl disable --now pinpilot.service
sudo mv /etc/systemd/system/pinpilot.service /etc/systemd/system/pinpilot.service.source-install
sudo mv /usr/local/bin/pinpilot /usr/local/bin/pinpilot.source-install
```

#### Package builds and releases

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

Tags publish both `.deb` files to GitHub Releases. After publication, the
**Publish APT repository** workflow collects packages from all stable releases
and deploys the signed repository to GitHub Pages.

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

### Install from source

From the repository checkout on a Debian/Ubuntu or Fedora host with network
access, run:

```sh
sudo bash deploy/install.sh
```

The installer builds the frontend, creates the `pinpilot` system user and
systemd unit, and stores the database and session key under `/var/lib/pinpilot`.
It restarts the service with the updated code when run again.

### Set up and manage PinPilot

On a new installation, create the first administrator from a terminal on the
server, then open `http://<pi-address>:8000` and sign in.

```sh
sudo pinpilot admin init             # Defaults to the username admin
sudo pinpilot admin list             # Show the administrator username
sudo pinpilot admin reset-password   # Reset the sole administrator's password
```

Both password prompts hide input. Resetting replaces the password hash and
revokes the account's saved login sessions. A service restart also closes any
live browser connections from revoked sessions. For a custom database location, pass
`sudo pinpilot --db /absolute/path/to/pinpilot.db admin reset-password`.
The service account must have access to that database.

```sh
systemctl status pinpilot
sudo journalctl -u pinpilot -f
sudo systemctl restart pinpilot
```

Service installs use terminal-only first-time setup. Development runs retain
browser setup by default.

### Two-factor authentication

Enable optional 2FA in **Settings → Account → Set up authenticator**. Scan the QR
code with Google Authenticator, Microsoft Authenticator, Apple Passwords, or another
TOTP app; manual setup keys also work. PinPilot uses the standard six-digit,
30-second SHA-1 TOTP format. Confirm a working code before enabling and save the
single-use recovery codes shown afterward. Keep the Pi and phone clocks synchronized.

Browser and CLI sign-ins require a code when 2FA is enabled. CLI scripts can pass
`--password-stdin --code-stdin` and supply the password and code on separate lines.
Password reset keeps 2FA enabled. If the authenticator and recovery codes are lost,
run `sudo pinpilot admin reset-2fa --yes` locally, then sign in and enroll again.
Security changes revoke older sessions. See the [2FA guide](frontend/app/help/en/settings.md#two-factor-authentication)
for enrollment, recovery, and backup details.

### Command-line tools

The installed `pinpilot` command also connects to the running service without
`sudo`. From a checkout, use `.venv/bin/python -m backend.cli` instead.

```sh
pinpilot status
pinpilot --username admin doctor
pinpilot --username admin workflow list
pinpilot --username admin workflow run WORKFLOW_ID
pinpilot --username admin project export project.json
pinpilot --username admin project import project.json --dry-run
pinpilot --username admin project import project.json --yes
```

Except for public `status`, service commands prompt for the administrator password
and revoke their temporary login session afterward. Put global options before the
command: `--url` (or `PINPILOT_URL`) selects the service, `--timeout` sets the
per-request timeout, and `--password-stdin` reads a password from a protected input
stream for scripting. Remote sign-in should use HTTPS. Results are JSON, with a
nonzero exit code for failures. The default URL is `http://127.0.0.1:8000`.

Project export refuses to overwrite a file and uses the UI's credential-excluding
configuration format, rather than a full database backup. Import adds to the
workspace and requires `--yes`; use `--dry-run` first. Imported workflows remain paused until started in the UI. Workflow run executes an enabled, published manual
workflow. If a request times out, check the workspace before retrying.
See the [command-line guide](frontend/app/help/en/cli.md) for mappings,
diagnostic limits, scripting, and administrator recovery.

### Serve the app over HTTPS

PinPilot can serve the dashboard, API, and Socket.IO connections directly over
HTTPS using Uvicorn's TLS support. HTTP remains the default. Obtain a TLS
certificate for the hostname you use to access PinPilot and its matching
private key, both in PEM format. The certificate file should include any
intermediate certificates.

For a service installation, place the files at
`/etc/pinpilot/tls/fullchain.pem` and `/etc/pinpilot/tls/privkey.pem`.
Make the directory accessible to the `pinpilot` group and keep the private key
readable only by root and that group (directory mode `0750`, key mode `0640`).
The service's filesystem restrictions prevent reading certificates under
`/home`. Keep certificates and private keys outside the repository.

Create or edit `/etc/pinpilot.env` as root and add:

```ini
UVICORN_SSL_CERTFILE=/etc/pinpilot/tls/fullchain.pem
UVICORN_SSL_KEYFILE=/etc/pinpilot/tls/privkey.pem
PINPILOT_COOKIE_SECURE=1
PINPILOT_CORS_ORIGINS=https://pi.example.com:8000
```

Replace `pi.example.com` with your certificate hostname. The allowed origin
must match the browser's HTTPS address, including the port, for Socket.IO live
connections. List multiple allowed origins separated by commas if needed.

The service reads this optional file on startup; it overrides the unit's
default environment settings. Restart PinPilot, then open
`https://<certificate-hostname>:8000` and sign in again:

```sh
sudo systemctl restart pinpilot
```

Port 8000 now accepts HTTPS only. Restart the service after renewing or
replacing the certificate. To return to HTTP, remove both `UVICORN_SSL_*`
entries, set `PINPILOT_COOKIE_SECURE=0`, and remove or update
`PINPILOT_CORS_ORIGINS`, then restart.

For a local checkout, set the same four variables in `.env`, load it using
the [local configuration instructions](#local-configuration), build the
frontend with `npm --prefix frontend run build`, and start `./dev-backend.sh`.
Open the HTTPS backend on port 8000 to use the built dashboard. These TLS
settings do not enable HTTPS on the Nuxt development server on port 3000.
A self-signed certificate requires trusting it on each client before use.

Alternatively, terminate TLS at a reverse proxy and keep the backend on HTTP.
Set `PINPILOT_COOKIE_SECURE=1` for the HTTPS UI and configure
`PINPILOT_CORS_ORIGINS` if it uses a separate origin.

For packaged Python drivers, custom browser panels, and typed automation chains, see the [plugin protocol v2 author guide](docs/plugin-protocol-v2.md).
For guided USB provisioning, see [Pico MQTT setup](docs/PICO_MQTT.md).

For pinout schemas, device bindings, and Pico setup, see [Hardware interface plugins](docs/HARDWARE_INTERFACES.md).

## Open source

PinPilot is licensed under the [MIT License](LICENSE). The license text is
also available under **Settings → About PinPilot**.

Third-party notices are available there and in the repository for [frontend
libraries and build tools](frontend/public/licenses/frontend-dependencies.txt),
[backend and plugin dependencies](frontend/public/licenses/backend-dependencies.txt),
and [bundled fonts](frontend/public/licenses/).

### Safety and disclaimer

PinPilot, its wiring diagrams, guides and examples are provided as is, without
warranties of accuracy or suitability. Incorrect wiring, incompatible components
or unexpected automation behavior can cause equipment damage, data loss, fire
or injury. Disconnect power before changing connections, verify pin numbering,
voltage and current limits against manufacturer documentation, and test safely
before operating real equipment. You are responsible for your wiring,
configuration and use. To the extent permitted by applicable law, PinPilot's
authors and contributors disclaim liability for damage or injury arising from
use of the software or guides. Do not rely on PinPilot for safety-critical
applications.

To show a source repository link there, set `PINPILOT_REPOSITORY_URL` to the
repository's HTTPS URL before starting the development frontend or building
the production frontend. Export it before running `deploy/build-deb.sh` or
pass it to the source installer with
`sudo env PINPILOT_REPOSITORY_URL=… bash deploy/install.sh`.
