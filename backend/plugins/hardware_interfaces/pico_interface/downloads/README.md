# PinPilot Pico firmware

Install the matching MicroPython UF2 for your Pico, then connect it to the PinPilot server in normal mode with a USB data cable. In real hardware mode, open **Hardware → Add hardware interface** and choose **Raspberry Pi Pico (RP2040)** for a wired Pico or **Raspberry Pi Pico W (RP2040)** for a Pico W or Pico 2 W. [Raspberry Pi MicroPython installation](https://www.raspberrypi.com/documentation/microcontrollers/micropython.html)

- **USB serial or GPIO UART.** Enter the connection settings and choose **Install firmware**. PinPilot generates `settings.py`, uploads it with `main.py`, and restarts the board. For GPIO UART, enter the Pico's USB serial device under **Firmware USB path**. To update the firmware, open the saved interface and choose **Install firmware** again.
- **MQTT over Wi-Fi.** Select **MQTT** and follow the wizard to connect the Pico, enter the Wi-Fi and broker details, and choose **Install PinPilot firmware and connect**. PinPilot installs the MQTT library if needed, uploads and checks the firmware and settings, then waits for the Pico to reply over MQTT. See the [Pico MQTT setup guide](../../../../../docs/PICO_MQTT.md).
- **Updates over MQTT.** After one USB setup in PinPilot, use the same **Install PinPilot firmware and connect** button. The wizard shows when it can update wirelessly. The board keeps its saved connection settings and restores the previous app if PinPilot cannot confirm the new app. Use USB to change the connection settings or upgrade MicroPython.

For a manual file-based installation, use the supplied `main.py` and `settings.example.py`. Rename a copy of the example to `settings.py`, fill in the values, and copy both files to the Pico with a tool such as Thonny. Run USB setup in PinPilot to enable automatic wireless updates.

| Transport in settings.py | Connection |
|---|---|
| `usb` | Use a USB data cable and select **USB serial** in PinPilot. Enter the Linux device path, preferably a stable path under `/dev/serial/by-id/`. |
| `uart` | Select **GPIO UART** and enter the Pi's configured UART device. Enable the Pi UART and disable its serial login console. With 3.3 V logic, connect Pi GPIO14/TX to Pico GP1/RX, Pi GPIO15/RX to Pico GP0/TX, and connect ground. |
| `mqtt` | On a wireless model, install `umqtt.simple` and set Wi-Fi and broker settings. Select **MQTT** and enter the same broker and board ID in PinPilot. Give both clients access to that board's `pinpilot/pico/<board-id>/request` and `/reply` topics on a private broker. The firmware connects over plain MQTT. |

Restart the board after provisioning. Enter the same Board ID in PinPilot and save the interface. To add an external **LED**, choose the Pico under **Connected through**, assign **Signal** to a free Pico GPIO, and set **Initial brightness**. Wire the GPIO to the LED through a current-limiting resistor and connect its other leg to Pico ground. The Pico supports analog inputs, digital edge capture, timed sensors, PWM, servos, and I²C and SPI peripherals.

The onboard LED gives a short flash every two seconds while waiting for PinPilot. It stays lit after PinPilot contacts the board and briefly dips on GPIO, PWM, servo, shift-register, and I²C writes. If the board hears nothing from PinPilot for 12 seconds, the waiting flash resumes. To add this indicator to an existing setup, replace `main.py` and restart the Pico.

If USB serial is unavailable, check for the Pico under `/dev/serial/by-id/` or `/dev/ttyACM*` on the Pi. If neither shows the board, try a known USB data cable connected directly to the Pi. To check whether the USB link works, hold BOOTSEL while reconnecting the board. The Pi should detect it as a USB drive named RPI-RP2 or RP2350. Reconnect normally to return to MicroPython. Close Thonny or any serial monitor before letting PinPilot use the port. [Raspberry Pi BOOTSEL instructions](https://www.raspberrypi.com/documentation/microcontrollers/pico-series.html#reset-flash-memory)

The firmware also supports a [stacked 74HC595, MCP3008, or PCA9685](../../../../../docs/HARDWARE_INTERFACES.md#stack-interfaces). Update `main.py` on an existing board before selecting it as the parent interface.

For PWM, choose GPIOs on different channels. GP0 and GP16 are examples of pins that share one channel. Two channels on the same slice must use the same frequency. PinPilot uses 50 Hz for servos and 1 kHz for dimming. [MicroPython Pico PWM reference](https://docs.micropython.org/en/v1.28.0/rp2/quickref.html#pwm-pulse-width-modulation)

The firmware reports its supported operations through `hello`. See the [interface protocol](../../../../../docs/HARDWARE_INTERFACES.md#connect-a-device-or-another-interface) for request formats. USB and UART use newline-delimited JSON at 115200 baud. MQTT carries the same JSON on the per-board request and reply topics. The board echoes the request ID, board ID, and protocol version so PinPilot can match replies. MQTT messages are transient. PinPilot continues sampling configured devices when the Pico reconnects.

## View a DHT pin

Install the DHT11/DHT22 plugin from **Plugins → Marketplace** and attach the device to a Pico GPIO. Run **Read sensor** to initialize the pin and read temperature and humidity. In the Pico pinout, enable **Live** to see the raw HIGH or LOW level. Update the board to the bundled firmware if an older version does not report that pin.

## Addressable 1-wire LEDs

Select **Addressable 1-wire LEDs** and connect its DIN terminal to a free Pico GPIO. Configure the LED count (up to 1024), color order (RGB or RGBW variants), and signal frequency (typically 800000 Hz for WS2812B and SK6812). Strips, rings, and matrices use the same zero-based pixel sequence. Set individual pixels, fill, or submit a complete frame in physical wiring order; turn off auto-show to stage updates and send them together with Show.

Update the Pico firmware before using this capability. Supply LEDs from an appropriately rated external supply, connect the supply and Pico grounds, and use a suitable logic-level shifter when the LEDs require 5 V data.

## Board commands

Install the updated firmware, then open **Hardware** and choose **Run plugin** on the Pico. The same actions work over USB, GPIO UART and MQTT. Connect checks the configured board. Use `auto` for its saved connection or `list` for local ports and serial numbers (the configured topic on MQTT). A path, `port:path` or `id:serial` must match this device. On MQTT use `id:board_id`. To switch boards edit the hardware settings. Disconnect closes the host connection and pauses automatic connection checks until another device operation needs it. Attached devices can reconnect immediately. Wait pauses the host action for up to five seconds. Use separate actions in a workflow to chain commands.

Board information, storage usage, the root directory listing and garbage collection are available without Python access. Reset, interpreter restart and bootloader entry acknowledge the request before restarting. Acknowledgment does not verify a successful reboot. Bootloader mode requires physical access to resume normal operation.

For trusted connections only, enable **Allow remote Python and folder mounts** and reinstall firmware (manual installs use `ALLOW_PYTHON = True`). Disable it and reinstall to revoke access. Anyone able to send requests, including MQTT publishers, can then read board credentials, modify flash or stop automation. Restrict broker access and avoid retained commands. Keep secrets out of commands and results.

- The Python prompt accepts one expression or statement block per submission. It shares variables with Evaluate and Execute until restart. Run accepts a local UTF-8 script and uses fresh globals. The script runs in RAM. Its own writes can persist.
- Output captures direct print calls and expression results up to 2,048 characters. Keep commands short enough for the two-second reply window. Execute can return before execution, discarding output and errors. Long-running code blocks board communications even in this mode. A timeout does not cancel code.
- Mount copies a small UTF-8 folder into RAM as a read-only snapshot at `/remote`. Review the JSON before sending. Try `open('/remote/example.txt').read()` in the prompt. Unmount before replacing it. Local edits require a fresh upload. Encoded command arguments including JSON escaping must fit in 8,900 bytes.
