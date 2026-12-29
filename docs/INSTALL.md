# Install and configure PinPilot

## Install as a Linux service

### Install with APT on Debian 13 or Raspberry Pi OS Trixie

PinPilot publishes packages for `arm64` and `armhf` (ARMv7 and newer).
If you previously installed from source, follow the [source installation migration steps](#migrate-from-a-source-installation) first.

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

#### Migrate from a source installation

If you previously ran `deploy/install.sh`, run these commands before installing
the package. The package uses the existing `/var/lib/pinpilot` state and
systemd drop-ins. If a drop-in references `/opt/pinpilot`, update it for
`/usr/lib/pinpilot` before starting the packaged service.

```sh
sudo systemctl disable --now pinpilot.service
sudo mv /etc/systemd/system/pinpilot.service /etc/systemd/system/pinpilot.service.source-install
sudo mv /usr/local/bin/pinpilot /usr/local/bin/pinpilot.source-install
```

See [package builds and releases](DEVELOPMENT.md#package-builds-and-releases) for CI artifacts, release tags, and the optional APT repository.

### Install from source

From the repository checkout on a Debian/Ubuntu or Fedora host with network
access, run:

```sh
sudo bash deploy/install.sh
```

The installer builds the frontend, creates the `pinpilot` system user and
systemd unit, and stores the database and session key under `/var/lib/pinpilot`.
To upgrade, run the installer from a checkout of the newer release. It removes
obsolete bundled plugin files, rebuilds bundled recovery copies from that
release, and restarts the service. User-installed plugins under
`/var/lib/pinpilot` are preserved.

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

### Account and CLI

Use [Settings](../frontend/app/help/en/settings.md#two-factor-authentication) to enroll an authenticator and save recovery codes. See [Command-line tools](../frontend/app/help/en/cli.md) for diagnostic checks, scripted login, workflow runs, and project transfer.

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
the [local configuration instructions](DEVELOPMENT.md#local-configuration), build the
frontend with `npm --prefix frontend run build`, and start `./dev-backend.sh`.
Open the HTTPS backend on port 8000 to use the built dashboard. These TLS
settings do not enable HTTPS on the Nuxt development server on port 3000.
A self-signed certificate requires trusting it on each client before use.

Alternatively, terminate TLS at a reverse proxy and keep the backend on HTTP.
Set `PINPILOT_COOKIE_SECURE=1` for the HTTPS UI and configure
`PINPILOT_CORS_ORIGINS` if it uses a separate origin.

## Connect an MQTT broker

For MQTT workflow triggers and actions, open **Settings → Workflow MQTT**.
Enable Workflow MQTT, enter the broker host and connection details, and choose
**Test connection** before saving. For authentication, enter a username and
select a saved credential or enter the password. Home and **Diagnostics** show
the connection status.

To configure the broker on the host instead, set `PINPILOT_MQTT_HOST` in the
systemd service drop-in and restart. Set
`PINPILOT_MQTT_TLS=1` for TLS with the system trust store. The default port is
1883 for TCP or 8883 for TLS. Override it with `PINPILOT_MQTT_PORT` if needed.
For authentication, provide `PINPILOT_MQTT_USERNAME` and
`PINPILOT_MQTT_PASSWORD` in the service environment.

App settings take precedence over the environment. Choose **Use host
configuration** to clear the app settings and use the service environment.

Choose **MQTT message received** as a workflow trigger or **Publish MQTT message** as an action,
using exact topic names. Incoming messages expose the topic, text, parsed JSON
when available, and retained flag. To receive retained messages, opt in on
the trigger. PinPilot ignores messages published by its own connection.

## Repository link

To show a source repository link in **Settings → About PinPilot**, set `PINPILOT_REPOSITORY_URL` to the
repository's HTTPS URL before starting the development frontend or building
the production frontend. Export it before running `deploy/build-deb.sh` or
pass it to the source installer with
`sudo env PINPILOT_REPOSITORY_URL=… bash deploy/install.sh`.
