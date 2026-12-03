# PinPilot

Self-hosted hardware automation for Raspberry Pi and Linux. PinPilot runs as a
FastAPI/Socket.IO service and serves its Nuxt control panel from the same host.

## Repository layout

```text
PinPilot/
├── backend/
│   ├── auth.py              # Initial admin, password hashing, signed sessions
│   ├── board.py             # Board detection, header map, pin capabilities
│   ├── db.py                # SQLite schema and connections
│   ├── hardware.py          # gpiozero drivers, pin allocation, custom buses
│   ├── main.py              # REST API, workflow dispatch, webhooks, Socket.IO
│   └── requirements.txt
├── frontend/
│   ├── app/pages/           # Login, first-run setup, control dashboard
│   ├── app/stores/          # Pinia API and live state
│   ├── app/assets/css/      # Tailwind CSS
│   └── nuxt.config.ts
├── deploy/
│   ├── build-deb.sh         # Build the APT-installable package on Trixie
│   ├── install.sh           # Build and install on Debian/Ubuntu or Fedora
│   └── pinpilot.service     # systemd service template
└── README.md
```

## Develop locally

Use Python 3.10+ and Node.js 22.22+. Install Mosquitto for a local MQTT broker
and install the app dependencies once.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.txt
npm --prefix frontend ci
```

Run each launcher from the repository root in its own terminal.

```sh
./dev-backend.sh
./dev-frontend.sh
```

The backend uses simulated GPIO, reloads on code changes, and enables the
trusted Node.js and Python script runtimes. It starts Mosquitto on
`127.0.0.1:1883` unless a broker is already listening there. Set
`PINPILOT_MQTT_HOST` to connect to a different broker. The frontend reloads as
you edit it and proxies API and Socket.IO requests to the backend on port 8000.
`NUXT_DEV_BACKEND_URL` can point it at another backend.

Open `http://localhost:3000`. The first visit goes to the one-time admin setup
page. Sessions use HttpOnly, SameSite=Lax signed cookies. Passwords are
PBKDF2-hashed. To use HTTPS behind a TLS reverse proxy, set
`PINPILOT_COOKIE_SECURE=1` and set `PINPILOT_CORS_ORIGINS` to the UI origin.

Switch between English and German under Settings → Appearance. PinPilot
remembers the choice in your browser.

The SQLite file defaults to `backend/data/pinpilot.db`; set `PINPILOT_DB_PATH`
and `PINPILOT_SECRET_FILE` to change persistence locations. GPIO mode accepts
`auto`, `mock`, or `real`. `auto` asks gpiozero to select an installed pin
factory and uses MockPin where real GPIO is unavailable.

To recover a development account, run from the repository root with the same
`PINPILOT_DB_PATH` as the backend:

```sh
.venv/bin/python -m backend.cli admin list
.venv/bin/python -m backend.cli admin reset-password
```

## Test on a Raspberry Pi

From the Mac checkout, run the automated backend suite on the Pi over SSH.
Replace `pi.local` with your SSH alias or `user@hostname` if needed.

```sh
bash deploy/pi-dev.sh test pi.local
```

The command syncs changed backend files, including uncommitted changes, into
`~/pinpilot-dev/backend`. It reuses a Pi-side Python environment and installs
dependencies on the first run and when `backend/requirements.txt` changes. The
suite runs on the Pi with simulated GPIO and disposable state. The Pi needs
`rsync`, Python 3.11 or newer with `venv`, and the build tools used by the
Linux installer.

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
buttons, relay modules, active buzzers, PIR motion sensors, DHT22, HC-SR04,
servos, custom I²C register reads/writes, and custom SPI transfers. Digital
pin ownership is exclusive. The I²C custom driver requires BCM2/3, and the SPI
driver uses the standard SPI0 MOSI/MISO/SCLK/CE0 route; unsupported pin/bus
choices are rejected. Sensors publish live Socket.IO state. Button and PIR
events can start workflows that drive outputs or send webhooks.

Device plugins are one Python file per device. Install and remove third-party
plugin files from **Settings → Device plugins**; each file declares its pins,
interface, options, and GPIO Zero factory. The plugin directory defaults to the
folder beside the database, or can be set with `PINPILOT_PLUGIN_DIR`. Plugins
run as the PinPilot service account, so install only source you trust.
Peripheral-specific displays, analog sensors, cameras, and other hardware need
their own driver; analog sensors generally require an ADC because Raspberry Pi
GPIO is digital.
The official [Raspberry Pi hardware documentation](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html)
lists the board pin functions and electrical limits. GPIO is 3.3V logic: use
appropriate resistors, level shifters, and driver boards, and never connect
motors or relay coils directly to GPIO.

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

- Use **Starter projects** to assign GPIO devices to a button light, a pair of
  motion-light workflows, or a temperature logger. Review and publish each draft
  in **Automations**.
- Use **Schedule** for fixed intervals in seconds, minutes, or hours, or for
  a daily, weekly, or monthly run at a local time in an IANA timezone. Monthly
  schedules skip months that lack the selected day. PinPilot skips
  occurrences during downtime and skips nonexistent local times in spring.
  It runs once for repeated local times in autumn.
- Use **Device history** to record output values from hardware and data sources.
  There is at most one stored sample per port per minute and seven days of
  retention. A workflow can also record its own sample. Threshold triggers
  evaluate live readings and support a minimum duration and a reset threshold.
- In **Run History**, replay a failed step with recorded inputs and fixtures
  without invoking device actions. Restore a previous published revision
  while keeping the current draft and pause state.
- Under **Settings → Project transfer**, export device and workflow
  configuration. Review the file before sharing it, especially inline code
  and free-form text. On import, remap devices or pins and re-enter credentials
  as needed. Published workflows arrive paused.
- **Diagnostics → Backend logs** shows recent PinPilot messages from the
  current process. For earlier messages or when the UI is unavailable, use
  `sudo journalctl -u pinpilot -n 50 --no-pager`.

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

Run `dpkg --print-architecture` on the target to choose the `armhf` (32-bit)
or `arm64` (64-bit) package. The 32-bit build targets ARMv7 and newer hardware.
[GitHub Releases](https://github.com/esparham/PinPilot/releases)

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

Tags publish both `.deb` files to GitHub Releases. To let users install by package
name and receive updates through APT, create a public Cloudsmith Debian
repository. Configure GitHub OIDC with a service account that can upload to
that repository. Restrict its trust to this GitHub repository and tag builds
using the `repository` and `ref_type` claims. [Debian repository setup](https://docs.cloudsmith.com/formats/debian-repository) · [GitHub OIDC setup](https://docs.cloudsmith.com/authentication/setup-cloudsmith-to-authenticate-with-oidc-in-github-actions)

Add the `CLOUDSMITH_WORKSPACE`, `CLOUDSMITH_REPOSITORY`, and
`CLOUDSMITH_SERVICE_SLUG` slugs under **Settings → Secrets and variables →
Actions → Variables**. Once configured, each release tag also uploads both
packages to the signed `debian/trixie` repository.

Users add your repository and its signing key once using the setup instructions
Cloudsmith generates for Debian Trixie. Then they can run:

```sh
sudo apt update
sudo apt install pinpilot
```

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
already-connected live dashboards. For a custom database location, pass
`sudo pinpilot --db /absolute/path/to/pinpilot.db admin reset-password`.
The service account must have access to that database.

```sh
systemctl status pinpilot
sudo journalctl -u pinpilot -f
sudo systemctl restart pinpilot
```

Use a TLS reverse proxy for access beyond a trusted local network. Service
installs use terminal-only first-time setup. Development runs retain browser
setup by default.

For packaged Python drivers, custom browser panels, and typed automation chains, see the [plugin protocol v2 author guide](docs/plugin-protocol-v2.md).

## Open source

PinPilot is licensed under the [MIT License](LICENSE). The license text is
also available under **Settings → About PinPilot**.

To show a source repository link there, set `PINPILOT_REPOSITORY_URL` to the
repository's HTTPS URL before starting the development frontend or building
the production frontend. Export it before running `deploy/build-deb.sh` or
pass it to the source installer with
`sudo env PINPILOT_REPOSITORY_URL=… bash deploy/install.sh`.
