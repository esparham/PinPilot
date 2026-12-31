<p align="center">
  <a href="https://www.youtube.com/watch?v=jZUrm-jqIeo">
    <img src="https://img.youtube.com/vi/jZUrm-jqIeo/maxresdefault.jpg" width="800" alt="Watch the PinPilot demo">
  </a>
</p>

<h1 align="center">PinPilot</h1>

<p align="center"><strong>Self-hosted hardware automation for Raspberry Pi and Linux</strong></p>

<p align="center">
  <a href="https://github.com/esparham/PinPilot/releases/latest">Download</a> ·
  <a href="frontend/app/help/en/README.md">User guide</a> ·
  <a href="https://github.com/esparham/PinPilot-Plugins">Official plugins</a> ·
  <a href="docs/DEVELOPMENT.md">Develop</a>
</p>

![PinPilot Hardware workspace showing a Raspberry Pi 4 and MQTT-connected Pico, with their pinouts and attached devices](docs/images/Readme.png)

PinPilot brings your pins, sensors, data sources, and workflows into one browser workspace. Map a device to a pin, test its output, and use that output to drive an automation. Run everything on your own host, with simulated GPIO available for trying out workflows.

## What you can do

| | |
| --- | --- |
| **Wire and inspect hardware** | See connections and live pin states for the host GPIO header, a 74HC595, or a Raspberry Pi Pico. [Hardware guide](frontend/app/help/en/hardware.md) |
| **Build and test automations** | Trigger visual workflows from device events, schedules, thresholds, MQTT, or webhooks. Inspect runs, reuse subworkflows, and model persistent state. [Automations](frontend/app/help/en/automations.md) · [State machines](frontend/app/help/en/state-machines.md) |
| **Bring in data and record outputs** | Use HTTP, files, scripts, AI, and other sources. Record and browse output values over time or store workflow results in SQLite. [Data sources](frontend/app/help/en/sources.md) · [Output history](docs/RECIPES.md#record-and-inspect-output-history) |
| **Add integrations** | Install official add-ons from **Plugins → Marketplace**, upload a trusted v2 package, or develop your own in VS Code. [Manage plugins](frontend/app/help/en/plugins.md) · [Write a plugin](frontend/app/help/en/plugin-development.md) |

## Install as a Linux service

On **Debian 13** or **Raspberry Pi OS Trixie**, [add the PinPilot APT repository](docs/INSTALL.md#install-with-apt-on-debian-13-or-raspberry-pi-os-trixie) once. Then install PinPilot and create the administrator on the host.

```sh
sudo apt install pinpilot
sudo pinpilot admin init
```

Use `apt-cache madison pinpilot` to list available versions and `sudo apt install pinpilot=0.2.0` to choose a specific version.

Open `http://<pi-address>:8000` from your local network and sign in. For source installation on Debian, Ubuntu, or Fedora, run `sudo bash deploy/install.sh` from the checkout. See the [installation guide](docs/INSTALL.md) for upgrades, systemd, TLS, and broker configuration.

Follow [Getting started](frontend/app/help/en/getting-started.md) to make a simulated button toggle an LED, or open **Help** inside PinPilot.

## Plugins

PinPilot ships essential GPIO tools, the Pico and 74HC595 interfaces, and data sources such as HTTP request, System clock, and SQLite Database. The [PinPilot-Plugins repository](https://github.com/esparham/PinPilot-Plugins) provides optional hardware, interfaces, and integrations such as DHT11/DHT22, MCP3008, Bluetooth LE, and Telegram Bot.

Open **Plugins → Marketplace** to install an add-on. Use **Updates** for newer compatible packages and **Installed** to inspect packages or upload a trusted `.pinpilot.zip`. After upgrading from a version that bundled an add-on you use, install its matching package and restart PinPilot so the service can reopen the saved device. [Plugin guide](frontend/app/help/en/plugins.md)

## Documentation

| If you want to… | Read |
| --- | --- |
| Install, upgrade, configure TLS, or connect MQTT | [Installation and configuration](docs/INSTALL.md) |
| Wire an interface or provision a wireless Pico | [Hardware interfaces](docs/HARDWARE_INTERFACES.md) · [Pico MQTT setup](docs/PICO_MQTT.md) |
| Set up AI, scripts, SQLite, or webhooks | [Recipes](docs/RECIPES.md) |
| Use the CLI or move a project | [Command-line tools](frontend/app/help/en/cli.md) · [Project transfer](frontend/app/help/en/settings.md#project-transfer) |
| Work on the app or understand its API | [Development](docs/DEVELOPMENT.md) · [Architecture](docs/ARCHITECTURE.md) |
| Write or package a plugin | [VS Code extension](vscode-extension/README.md) · [Plugin protocol v2](docs/plugin-protocol-v2.md) |

## Develop locally

Use Python 3.10+ and Node.js 22.22+. Follow the [development setup](docs/DEVELOPMENT.md#develop-locally) to run the backend with mock GPIO and open the frontend at `http://localhost:3000`.

### Local configuration

See [environment settings](docs/DEVELOPMENT.md#local-configuration) for `.env`, the SQLite path, MQTT, and script runtimes.

### Run tests and build

See [test and build commands](docs/DEVELOPMENT.md#run-tests-and-build) for disposable backend state, the static Nuxt build, and browser checks.

## Open source

PinPilot uses the [MIT License](LICENSE). See **Settings → About PinPilot** or the [third-party notices](frontend/public/licenses/) for dependency and font licenses.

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
