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

## Set up the Pico in Hardware

With real hardware enabled, open **Hardware → Add hardware interface → Raspberry Pi Pico W (RP2040)**. Use that interface type for both the Pico W and Pico 2 W. Enter a device name and select **MQTT** as the transport.

1. **Connect the Pico.** Plug it into the PinPilot server with a USB data cable. If it appears in BOOTSEL mode, install the matching wireless MicroPython UF2 for [Pico W](https://micropython.org/download/RPI_PICO_W/) or [Pico 2 W](https://micropython.org/download/RPI_PICO2_W/). Once it restarts in normal mode, close Thonny or any serial monitor and click **Rescan**. The wizard selects the port when it finds exactly one board. If it finds several, choose the correct port. To enter a path manually, use **Advanced and diagnostics** and specify an absolute path or a COM port. Give the Pico a unique **Board ID**.
2. **Enter Wi-Fi and MQTT details.** Enter the 2.4 GHz Wi-Fi network and its password, the broker's LAN IPv4 address, and the broker username and password. Check the detected address if the server has several network adapters or a VPN. The Pico connects on TCP port 1883 with TLS off. The MQTT username accepts letters, digits, dot, underscore and internal hyphens. The Pico stores its connection credentials in plaintext, so restrict physical access.
   - If you already have a broker account, enter its details. PinPilot checks the login before changing the board.
   - To manage a local Mosquitto account, select **Create or update the MQTT account on the local broker** and confirm when starting setup. If **Broker setup options** shows **Enable local account creation**, copy the displayed command, run it on the PinPilot server, and click **Rescan**.
3. **Save and connect.** Click **Install PinPilot firmware and connect**. PinPilot saves the interface, installs the bundled MQTT library over USB if needed, and copies and verifies the firmware and settings. Keep the USB cable attached until the progress panel reports **The rebooted Pico responded to PinPilot.** Open **Activity details** to see completed steps.

For source installations, **Advanced and diagnostics** also offers **Back up .env and update PinPilot MQTT credentials**. This option backs up `.env` to `.env.bak` and updates `PINPILOT_MQTT_USERNAME` and `PINPILOT_MQTT_PASSWORD` after the Pico responds. Check the workflow broker host, port and TLS separately. Reload `.env` using [Local configuration](DEVELOPMENT.md#local-configuration) and restart PinPilot. Packaged services read `/etc/pinpilot.env`, which an administrator updates separately.

## Set up from the standalone CLI

Run the CLI from `backend/plugins/hardware_interfaces` so standalone setup loads only the Pico package. The CLI prompts for passwords privately and uses PINPILOT_MQTT_PASSWORD when set. It provisions the board and broker independently of the PinPilot device database. Use the same board ID and broker settings when adding the interface.

```sh
python -m pico_interface --board bedroom --username pico --ssid Home24
python -m pico_interface --board bedroom --username pico --ssid Home24 --diagnostics
```

Use `--host 192.168.1.20` to override LAN detection, `--port COM5` or `--port /dev/ttyACM0` to select a board, and `--sync-env` to update the project .env.

## When firmware needs an update

Open the saved Pico MQTT interface in **Hardware**. If the wizard reports **This Pico can update over MQTT**, choose **Install PinPilot firmware and connect**. You can leave USB disconnected. The same button uses USB when the board is offline, its settings have changed, or it needs a compatible launcher.

The first USB setup in PinPilot installs a board-specific update key and the launcher. If the board was provisioned with an older release, the standalone CLI, or a different PinPilot installation, run USB setup in the current installation once to enable wireless updates.

The board receives the bundled PinPilot app through its existing MQTT topics. It verifies the upload before trying it, then PinPilot confirms that the updated board replies over MQTT before making the update permanent. The Pico reboots during the update. If the trial app crashes or fails to receive confirmation, the launcher starts the previous app on the next boot.

Use USB setup to install MicroPython, change the board ID, transport, Wi-Fi or broker settings, change remote Python access, or refresh the USB-installed launcher. Wireless updates use the board’s saved settings. If a board has been changed outside PinPilot, run diagnostics with USB connected to compare its files.

## Diagnostics

Connect the Pico by USB, open its saved MQTT interface in **Hardware**, then choose **Advanced and diagnostics → Run Diagnostics**. Diagnostics uses the saved interface settings. It interrupts and restarts the board without writing firmware, broker files or environment settings. It summarizes available Linux journal entries and tests Wi-Fi and MQTT over USB. If the files match, a reply from the running Pico after reboot confirms connectivity even when the temporary USB network test fails. Raw board output and broker logs stay private.

| Code | Recovery |
| --- | --- |
| absolute, selectPort, usb | Check the absolute path, USB data cable, permissions and competing serial monitors. Rescan in normal mode. |
| uf2, library | Flash the matching wireless UF2 or rerun setup to reinstall umqtt.simple. |
| drift | Run USB setup again to synchronize the installed firmware and settings. |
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

The bundled MQTT library comes from [micropython-lib umqtt.simple](https://github.com/micropython/micropython-lib/tree/master/micropython/umqtt.simple). Its license is in the [bundled vendor directory](../backend/plugins/hardware_interfaces/pico_interface/vendor/).
