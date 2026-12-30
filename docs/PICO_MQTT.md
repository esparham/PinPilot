# Pico MQTT setup

Use a Pico W or Pico 2 W, a USB data cable and a 2.4 GHz network. Back up any files on the board first. The wizard runs on the PinPilot server. Plug the board into that machine or run the standalone CLI on the computer with the USB cable. The full GPIO service targets Linux.

## Prepare the host once

For the full local service, use the [development setup](DEVELOPMENT.md#develop-locally). For the portable CLI alone, install Python 3.10+ and run the following in a virtual environment at the repository root.

```sh
python -m pip install -r backend/plugins/hardware_interfaces/pico_interface/requirements.txt
cd backend/plugins/hardware_interfaces
python -m pico_interface --scan
```

Choose one broker option.

* **Raspberry Pi OS / Debian with systemd** — Install or upgrade PinPilot using the Debian package or `deploy/install.sh`. With the updated service, select **Install Mosquitto** in the Pico MQTT wizard when prompted. Confirm the APT package list refresh and installation of mosquitto, mosquitto-clients and iproute2. The button appears only when the packages are missing and the service has access to the installer socket. No terminal or sudo password is needed in the browser. The service keeps its systemd protections. The subsequent setup step enables LAN access.
* **Standalone Linux CLI or unmanaged checkout** — An administrator can run `sudo ./deploy/install-pico-broker.sh "$(id -gn)"` from the repository root for a private primary group. Ensure the USB user belongs to dialout and log in again after group changes. The socket grants the selected group permission to install the fixed packages, replace any broker account, enable the authenticated LAN listener and restart Mosquitto. Use a trusted group. The packaged service restricts this access to the pinpilot group.
* **macOS** — Use Homebrew Mosquitto with its default configuration or start Docker Desktop or Podman. PinPilot checks both Homebrew configuration locations, maintains one marked block and restarts the user service. Existing custom listener or authentication directives require an externally managed broker.
* **Windows** — Start Docker Desktop with the WSL2 engine and run the CLI from Windows so COM ports are visible. The container uses a persistent named volume and publishes TCP 1883. Allow inbound TCP 1883 only from the private LAN in Windows Firewall if prompted. The scan reports a native Mosquitto configuration path if found. Use external mode for an existing native service. Free port 1883 before starting a container.
* **Existing broker** — Leave the local broker checkbox clear or pass `--external`. Use a reachable LAN IPv4 address and an existing authenticated account with publish and subscribe rights to the board's request and reply topics. The browser wizard checks that the account can log in before changing the board.

Use these plain MQTT connections only on an isolated trusted LAN. Firewall the listener from public networks. Managed setup changes the password for the selected username and restarts the broker, interrupting other clients. Back up any custom broker configuration first. Other accounts in the managed password file are preserved.

## Provision

1. If the board mounts as RPI-RP2 or RP2350, copy the matching wireless MicroPython UF2 for [Pico W](https://micropython.org/download/RPI_PICO_W/) or [Pico 2 W](https://micropython.org/download/RPI_PICO2_W/) to the drive. Hold BOOTSEL while reconnecting to replace incorrect firmware. Reconnect in normal mode and close Thonny, screen and minicom.
2. With real hardware enabled, open **Hardware → Add hardware interface → Raspberry Pi Pico W (RP2040)**. Name the interface, select MQTT and give the board a unique ID. Select a detected port when more than one board is present. For manual override use an absolute USB path or COM number. Check the detected LAN IP, especially with VPNs or multiple adapters. Never use localhost. Choose port 1883 and disable TLS.
3. Enter the 2.4 GHz SSID, Wi-Fi password and broker account. To create a new account or change its password on the local broker, select **Create or update the MQTT account on the local broker** and confirm when starting setup. The MQTT username accepts letters, digits, dot, underscore and internal hyphens. The Pico stores these secrets in plaintext. Keep physical access restricted.
4. Choose **Install PinPilot firmware and connect**. PinPilot saves the interface, tests WLAN support, installs the bundled umqtt.simple over USB if needed, configures the selected broker, and installs the app, launcher, updater and settings. After checking the installed files, the wizard reboots the Pico and waits for a reply from its running firmware over MQTT. Keep USB connected until completion. Rerun after correcting an error. Earlier steps may already have completed.
5. For source installations, optionally back up .env to .env.bak and update PINPILOT_MQTT_USERNAME and PINPILOT_MQTT_PASSWORD. Check the host, port and TLS settings separately. Reload `.env` as described under [Local configuration](DEVELOPMENT.md#local-configuration) and restart PinPilot. Packaged services read /etc/pinpilot.env and require administrator changes there. Leave the project .env option off for those services.

Run the CLI from `backend/plugins/hardware_interfaces` so standalone setup loads only the Pico package. The CLI prompts for passwords privately and uses PINPILOT_MQTT_PASSWORD when set. It provisions the board and broker independently of the PinPilot device database. Use the same board ID and broker settings when adding the interface.

```sh
python -m pico_interface --board bedroom --username pico --ssid Home24
python -m pico_interface --board bedroom --username pico --ssid Home24 --diagnostics
```

Use `--host 192.168.1.20` to override LAN detection, `--port COM5` or `--port /dev/ttyACM0` to select a board, and `--sync-env` to update the project .env.

## When firmware needs an update

Open the saved Pico MQTT interface in **Hardware** and choose **Install PinPilot firmware and connect**. The wizard uses MQTT when the Pico is reachable and its saved settings match. The first USB setup in PinPilot installs a board-specific update key and the launcher. If the board was provisioned with an older release, the standalone CLI, or a different PinPilot installation, run USB setup in the current PinPilot installation once.

The board receives the bundled PinPilot app through its existing MQTT topics. It verifies the upload before trying it, then PinPilot confirms that the updated board replies over MQTT before making the update permanent. The Pico reboots during the update. If the trial app crashes or fails to receive confirmation, the launcher starts the previous app on the next boot.

Use USB setup to install MicroPython, change the board ID, transport, Wi-Fi or broker settings, change remote Python access, or refresh the USB-installed launcher. Wireless updates use the board’s saved settings. If a board has been changed outside PinPilot, run diagnostics with USB connected to compare its files.

## Diagnostics

**Run Diagnostics** uses the saved interface. It interrupts and restarts the board without writing firmware, broker files or environment settings. It summarizes available Linux journal entries and tests Wi-Fi and MQTT over USB. If the files match, a reply from the running Pico after reboot confirms connectivity even when the temporary USB network test fails. Raw board output and broker logs stay private.

| Code | Recovery |
| --- | --- |
| absolute, selectPort, usb | Check the absolute path, USB data cable, permissions and competing serial monitors. Rescan in normal mode. |
| uf2, library | Flash the matching wireless UF2 or rerun setup to reinstall umqtt.simple. |
| drift | Save and set up again to synchronize main.py and settings.py. |
| ssid (-2), wifiAuth (-3), wifi | Verify 2.4 GHz availability, SSID, password and DHCP. Status 3 means connected. |
| helper, broker | Check the socket group, conflicting listeners and broker service logs. |
| mqtt, subscribe | Check credentials, listener and firewall for resets such as ECONNRESET (104). Check topic permissions. |
| mqttAuth | Check the case-sensitive MQTT username and the broker account password. |
| link | The USB checks passed, but the rebooted Pico did not reply. Run Diagnostics to check Wi-Fi and MQTT. Check permissions for both MQTT topics and confirm the board and PinPilot use the same Board ID and broker account. |

For a manual Linux check, substitute the detected port and board ID. Configure mosquitto_sub credentials in its private client configuration file. Avoid command-line passwords. Review journal output locally before sharing anything.

```sh
python -m mpremote connect list
python -m mpremote connect /dev/ttyACM0 exec "import network; print(hasattr(network, 'WLAN')); import umqtt.simple" reset
ss -lnt4 'sport = :1883'
journalctl -u mosquitto -n 30 --no-pager
mosquitto_sub -h 192.168.1.20 -p 1883 -t 'pinpilot/pico/bedroom/reply' -C 1 -W 10
```

The offline fallback comes from [micropython-lib umqtt.simple](https://github.com/micropython/micropython-lib/tree/master/micropython/umqtt.simple). Its license is in the [bundled vendor directory](../backend/plugins/hardware_interfaces/pico_interface/vendor/).
