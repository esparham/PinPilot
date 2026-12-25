# PinPilot Pico firmware

Install the MicroPython UF2 for your Pico model, then connect it to the Pi in normal mode using a USB data cable. With PinPilot running in real hardware mode, open **Hardware → Add hardware interface → Raspberry Pi Pico** and enter the interface settings. Choose **Install firmware** and confirm. PinPilot saves the interface, builds `settings.py` from its saved options, uploads it with `main.py`, and restarts the board. To update an existing Pico, edit its interface and choose **Install firmware** again. [Raspberry Pi MicroPython installation](https://www.raspberrypi.com/documentation/microcontrollers/micropython.html)

For GPIO UART or MQTT, enter the Pico USB serial device under **Firmware USB path** as well as the normal connection settings. For MQTT, enter the Pico's Wi-Fi settings and use a broker address reachable from the board. Install `umqtt.simple` on the board before selecting MQTT.

For manual installation, download `main.py` and `settings.example.py` under **Set up Pico firmware**. Rename a copy of the example to `settings.py`, fill in the values, and copy both files to the Pico with a tool such as Thonny.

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

## Addressable 1-wire LEDs

Select **Addressable 1-wire LEDs** and connect its DIN terminal to a free Pico GPIO. Configure the LED count (up to 1024), color order (RGB or RGBW variants), and signal frequency (typically 800000 Hz for WS2812B and SK6812). Strips, rings, and matrices use the same zero-based pixel sequence. Set individual pixels, fill, or submit a complete frame in physical wiring order; turn off auto-show to stage updates and send them together with Show.

Update the Pico firmware before using this capability. Supply LEDs from an appropriately rated external supply, connect the supply and Pico grounds, and use a suitable logic-level shifter when the LEDs require 5 V data.
