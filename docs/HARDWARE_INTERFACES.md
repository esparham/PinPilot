# Hardware interface plugins

Install MCP3008, ULN2003, L293D, or PCA9685 from **Plugins → Marketplace**. Their source is in [PinPilot-Plugins](https://github.com/esparham/PinPilot-Plugins/tree/main/plugins/hardware_interfaces). The 74HC595 and Pico interfaces are built in.

In **Hardware → Add hardware interface**, add the physical board or chip and configure its connection to the Raspberry Pi. Then add a device, select the interface under **Connected through**, and map each terminal to a pin or channel. The **Connection tree** shows the host and attached interfaces. Select a node to see its assigned connections and pinouts. Keep the device ID by editing an existing device. Its workflow actions and events stay available when it uses compatible hardware.

| Hardware interface | Compatible devices |
|---|---|
| 74HC595 | LEDs, relay modules, buzzers, LED boards, bar graphs, single-digit seven-segment displays and RGB LEDs with each channel fully on or off |
| Raspberry Pi Pico and Pico W | GPIO outputs, digital inputs and event capture, PWM, servos, timed sensors, I²C devices, SPI devices, and analog inputs on GP26–GP28 |
| MCP3008 | Analog inputs and rotary potentiometers on CH0–CH7 |
| ULN2003 | Four-phase unipolar stepper motors, such as the 28BYJ-48 |
| L293D | Two independently controlled DC motors |
| PCA9685 | Digital outputs and dimmable LEDs, including RGB and LED boards. Set the shared frequency to 50 Hz to connect servos. |

The **74HC595** provides eight digital outputs, Q0–Q7. Configure SER, SRCLK, and RCLK, and keep SRCLR high and OE low for always-enabled operation. Use current-limiting resistors for LEDs and logic-level inputs for relay modules and H-bridges.

For a **rotary potentiometer**, connect the middle wiper to an ADC channel. Connect the outer terminals to ground and the ADC reference voltage. The plugin publishes a position from 0 to 1 and emits threshold-crossing events. The Pico uses 3.3 V. With an MCP3008, keep the input within the converter's reference range. For a single channel, connect the built-in **Analog input** device to one of the MCP3008 channels.

The **PCA9685** defaults to I²C address 64 (0x40) on the Pi's I²C1 bus. Connect SDA to GPIO2 and SCL to GPIO3, share ground, and hold OE low to enable the outputs. Power the logic and bus pull-ups at 3.3 V when they connect directly to a Pi or Pico. [NXP data sheet](https://www.nxp.com/docs/en/data-sheet/PCA9685.pdf)

For an **L293D**, add the interface first and map IN1–IN4, 1,2 EN and 3,4 EN to six free Raspberry Pi GPIOs. Connect VCC1 to the 5 V logic supply, VCC2 to the rated motor supply and all ground pins to common ground. Add a **DC motor** device, choose the L293D under **Connected through**, and map FORWARD and BACKWARD to OUT1 and OUT2. The DC motor device requires an interface connection and uses no GPIO pins of its own. A second motor uses OUT3 and OUT4. The interface disables each bridge when its motor stops. Observe the L293D's current and thermal limits. [TI data sheet](https://www.ti.com/lit/ds/symlink/l293d.pdf)

For a **ULN2003 stepper motor driver** board, map IN1–IN4 to four free GPIOs, connect the board to the motor's rated supply and share ground with the Pi. Connect the unipolar motor's common lead to the positive motor supply. Add a **Unipolar stepper motor** device through the ULN2003 and map Coil 1–4 to OUT1–OUT4 in order. The Move half-steps action accepts positive or negative step counts. Adjust the half-step delay to suit the motor. Coils are released after a move unless Hold torque after movement is enabled. The position is a relative commanded step count. [TI data sheet](https://www.ti.com/lit/ds/symlink/uln2003a.pdf)

Choose **Raspberry Pi Pico (RP2040)** for USB serial or GPIO UART. **Raspberry Pi Pico W (RP2040)** also supports MQTT over Wi-Fi. Existing Pico interfaces appear as Pico W and retain their settings and bindings.

For a **Pico W** or **Pico 2 W** connected over Wi-Fi, follow the [Pico MQTT setup guide](PICO_MQTT.md). After the first USB setup, **Install PinPilot firmware and connect** can update a compatible Pico over MQTT. The wizard shows when USB is needed.

For USB serial or GPIO UART, follow the [Pico firmware installation instructions](../backend/plugins/hardware_interfaces/pico_interface/downloads/README.md).

## Interface workflow triggers

In a workflow, select an interface under **Device events** to trigger on its own events. The payload identifies the affected pin, channel or bridge. Use a condition to match a specific endpoint when needed.

| Interface | Events |
|---|---|
| 74HC595 | Output changed (pin, previous and current boolean values) |
| PCA9685 | Channel output changed (pin, previous and current duty cycle from 0 to 1) |
| MCP3008 | Sensor threshold on any of CH0–CH7 |
| Raspberry Pi Pico and Pico W | GPIO rising or falling edge, Sensor threshold on monitored analog pins |
| L293D | Motor started, stopped or changed direction (bridge and commanded direction) |
| ULN2003 | Stepper movement completed (signed half-step count and commanded position) |

For analog workflows, select **Sensor threshold** under **Time and thresholds**, choose the interface and a numeric channel, and enter the threshold, reset value, sampling interval and minimum duration. MCP3008 publishes CH0–CH7 as separate normalized readings from 0 to 1. Each workflow has independent threshold and reset settings and shares measurements from the interface.

The Pico can monitor one unassigned GPIO with an internal pull-up and any combination of GP26, GP27 and GP28. From the workflow trigger, select the Pico and choose **Configure analog inputs**. Add the desired pins under **Monitor analog inputs**, save, then select a numeric port in the trigger. Each selected analog pin becomes a numeric port, and monitored pins are reserved to avoid conflicting device assignments. The Pico drains captured GPIO edges and samples monitored analog pins every 500 ms, including when a threshold workflow requests a slower interval. Input edge events do not report an initial reading as a transition.

Existing workflows using the shared analog threshold events continue to use the interface's shared threshold setting. Use the per-workflow Sensor threshold trigger for independent thresholds on the same channel.

Output and motor events describe successful commands. A completed stepper movement reports its commanded position in half-steps.

## Stack interfaces

Add a **Raspberry Pi Pico** running the current PinPilot firmware. In **Add hardware interface**, choose the **74HC595**, select the Pico under **Connected through**, and map SER, SRCLK, and RCLK to three free Pico GPIOs. The Pico shifts and latches each byte locally. You can attach an **MCP3008** to four free Pico pins for MOSI, MISO, SCLK, and CS, or a **PCA9685** to two free Pico pins for SDA and SCL. Use external I²C pull-ups to the Pico's 3.3 V rail and share ground. Each remote PCA9685 currently reserves its own SDA/SCL pair.

Add an LED through the 74HC595 or PCA9685 as usual. The pinouts show both sides of each connection. To move an already-configured register to a Pico, edit the register and remap its three upstream terminals. Its children keep their endpoint assignments and workflow IDs. The driver initializes the outputs when the register opens. PinPilot rejects cycles and overlapping pin assignments.

## Publish an interface

In the [PinPilot extension for VS Code](../vscode-extension/README.md), choose **Hardware interface** as the **Plugin type**, then select **New plugin**. Edit the protocol 2 manifest and Python entry point. To test an interface, enter endpoint values such as `{"Q0": true}` as the parameters in the preview panel, then select **Run mock test**. Choose `exchange`, supply the upstream BCM pins, then enter a capability such as `digital_write`. Validate and export the ZIP, then install it on a mock host and inspect its pinout in **Hardware**.

Add `hardware_interface` to a device in the package's `devices` array. Use the existing `hardware` category and describe its upstream resources with `pin_roles`, manifest resource claims, or the `resolve` hook. For a minimal interface declaration:

```json
{
  "layout": "block",
  "pins": [
    {"id": "Q0", "label": "Q0", "position": 1, "role": "digital_write"},
    {"id": "GND", "label": "GND", "position": 2, "role": "ground"}
  ],
  "endpoints": [
    {"id": "Q0", "pin": "Q0", "capabilities": ["digital_write"]}
  ]
}
```

- Give each physical pin a stable ID, role, and position. Include supply and control pins in the physical pinout. Use `dual_inline` for two sides numbered consecutively around the package. Its diagram marks pin 1.
- Give each assignable endpoint a stable ID and reference its physical pin. Multiple endpoints can describe alternative operations on one pin. PinPilot assigns the physical pin exclusively.
- Set `upstream` to the physical pin IDs for the upstream BCM pins in `pin_roles` order. For a resource claim, specify `upstream_resource` as its zero-based index and list the physical pin IDs in shared-lines-then-exclusive-pins order.
- Return an object implementing `exchange(capability, values)` from `open_device`. The keys in `values` are endpoint IDs. Handle the entire batch in one call. Reads return a JSON object keyed by endpoint and use `null` as the request value. Use `context.mock` to exercise the driver without hardware. The interface driver owns the state and serializes each physical instance's operations.
- A `resolve` override can return `disabled_endpoints` or `disabled_capabilities` to omit connections and operations that are unavailable in the selected configuration.

See the [74HC595 example](../backend/plugins/hardware_interfaces/shift_register_74hc595/plugin.json) and the [MCP3008 example](https://github.com/esparham/PinPilot-Plugins/blob/main/plugins/hardware_interfaces/mcp3008_interface/plugin.json).


## Live pin monitoring

Every hardware interface can use Live mode. PinPilot automatically remembers successfully exchanged digital and PWM commands, normalized analog samples, and GPIO input levels. It maps endpoint IDs to the declared physical pins. Commanded outputs indicate the last successful command, while input values from ordinary transactions are labeled cached. Unsupported operations and pins without a reading remain unknown. Commands are cleared when the instance reopens, when an affected transaction fails, or when an action may have changed the provider's outputs directly.

For initialization values, fresh measurements, internal control pins, or richer diagnostics, declare `"pin_state": true` within `hardware_interface` in `plugin.json` and implement `read_pin_states()` on the interface instance returned by `open_device`.

```json
{
  "hardware_interface": {
    "pin_state": true
  }
}
```

Keep the existing pin and endpoint declarations alongside this property. The new hardware interface starter includes this declaration and a commanded-state example. PinPilot validates the flag and requires the hook when it is true. Set it to false to use automatic transaction tracking exclusively. When omitted, PinPilot detects an optional hook for compatibility with existing packages and otherwise uses transaction tracking. The flag advertises snapshot support. Whether a reading is physically measured, commanded, or cached is specified by its source in the snapshot.

PinPilot calls the hook during live monitoring, serialized with other instance operations. It may also inspect an interface that needs availability checks. It should inspect state without configuring pins, writing outputs, consuming events, or publishing workflow readings. The result uses physical pin IDs, including declared pins that have no assignable endpoint.

```python
from backend.plugins.sdk import PinStateSnapshot

class MyInterface:
    def read_pin_states(self) -> PinStateSnapshot:
        return {
            "pins": {
                "Q0": {"level": self.latched_value, "source": "commanded"},
                "CH0": {"normalized_value": self.read_adc(), "source": "measured"},
            }
        }
```

A snapshot can set `source` once at the top level when all readings share it. Otherwise each pin specifies its own source. Use `commanded` for written or inferred output states, `measured` for fresh readback, and `cached` for previously sampled inputs. The supported reading fields are `level` (boolean HIGH/LOW), `duty_cycle` (0–1), `normalized_value` (0–1 relative to the reference), `voltage` (volts), `active` (boolean), `high_impedance` (boolean), `mode` (`addressable_led_output` for addressable LED data), and `frequency_hz` (optional positive integer data rate in Hz). Omit pins with unknown values. Set `status` to `unavailable` or `unsupported` and return an empty `pins` mapping if the board cannot provide a snapshot. An absent status defaults to `ready`.

The hook replaces automatically tracked transaction values for that provider. All built-in hardware interfaces implement the same hook, and third-party packages can use it without host changes or a manifest-version change. Actual physical feedback requires hardware that can read the signal. The Pico firmware can sample an initialized DHT data line as HIGH or LOW. Use the DHT plugin's **Read sensor** action for decoded temperature and humidity.

## Connect a device or another interface

Declare a `terminals` array on a hardware device. Each entry has an `id`, a `label`, and the `capability` it requires. An interface plugin can declare its own upstream terminals alongside its downstream endpoints. Give each upstream terminal a `pin` to identify its physical position in the wiring preview. Use `optional_capabilities` to request extra operations from a compatible endpoint. The resolved list for each bound terminal is available in `context.terminal_capabilities`. A device with BCM pin roles or Linux bus resources can open the local hardware when `context.access` is absent. PinPilot uses the parent binding in place of the local hardware resource claims for attached devices. An interface-only device can require this method at open time. Set `local_only` on an action that requires a direct connection, such as PWM brightness. PinPilot omits that action and its controls when the device uses an interface. An action can instead declare `interface_capability` to keep it available when the connected hardware supports that operation, or `interface_only` to run a sampling action only on attached devices.

Call `context.access("analog_read", {"OUT": None})` with the device's terminal IDs. PinPilot translates those IDs to the provider's endpoint IDs and checks the requested capability against the saved assignment. PinPilot translates result keys back to the device's terminal IDs. Standard capabilities are:

| Capability | Request values | Result |
|---|---|---|
| `digital_write` | Boolean values, grouped in one request | `null` |
| `analog_read` | `null` per terminal | Normalized readings from 0 to 1 |
| `pwm_write` | Duty cycles from 0 to 1 | `null` |
| `shift_write` | Three terminals with an 8-bit integer on SER, `"clock"` on SRCLK, and `"latch"` on RCLK | `null` |
| `i2c_write` | An object containing a 7-bit `address` and byte array `data` on SDA, and `null` on SCL | `null` |
| `dht_read` | `DHT11` or `DHT22` per terminal | Temperature in °C and relative humidity percent |
| `digital_edges` | `null` per terminal | Current `pressed` state and an ordered `edges` list of boolean states. An optional `session` changes after a provider restart. |
| `servo_write` | Duty cycles from 0 to 1 on a 50 Hz signal, or `null` to disable the signal | `null` |
| `gpio_edges` | An object per terminal with `pull` (`up`, `down`, or `none`), `debounce_us`, and a unique `subscription` | Current `level`, ordered `edges` as `[sequence, timestamp_us, level]`, a boot `session`, and an optional `overflow` flag |
| `distance_read` | Timeout in microseconds on the trigger terminal, and `null` on echo | Echo pulse length in microseconds on echo, or a negative timeout result |
| `rc_read` | Charge timeout in microseconds per terminal | Charge time in microseconds, or a negative timeout result |
| `i2c_transfer` | Write values as in `i2c_write`, or a read object containing `address`, `register`, and `length` on SDA and `null` on SCL | Byte array on SDA for reads, `null` for writes |
| `spi_transfer` | An object containing byte array `data`, baud rate `speed`, and SPI `mode` on MOSI, `null` on MISO, `"clock"` on SCLK, and `"select"` on CS | Byte array on MISO |
| `addressable_led_write` | One data terminal with an object containing hexadecimal wire-order bytes `data` (1–4096 bytes) and `frequency` (400000 or 800000 Hz) | `null` |

| `uart_transfer` | TX object with `baudrate`, `data` (0–256 bytes), `length` (0–256), `timeout_ms` (1–500); RX is `null` | Received byte array on RX |
| `onewire_transfer` | DQ object with `scan` (boolean), `data` (0–256 bytes), `length` (0–256); a transfer begins with a reset | Byte array or array of 8-byte ROM addresses on DQ |
| `tone_write` | Signal object with `frequency` (10–100000 Hz) and `duty` (0–1) | `null` |
| `stepper_write` | STEP object with `steps`, `frequency` (100–100000 Hz), `direction` (0 or 1); DIR is `null`. Batch duration must be at most 500 ms. | `null` |
| `encoder_read` | A object with `window_ms` (1–500); B is `null` | Signed count of A rising edges, using B for direction, on A |
| `frequency_read` | Signal object with `window_ms` (1–500) | Rising-edge frequency in Hz on signal |
| `ir_send` | Signal object with `durations_us`, alternating 38 kHz carrier marks and spaces, up to 256 durations and 500 ms total | `null` |

The Pico firmware implements these operations for consumer plugins through the standard hardware interface protocol. UART requires hardware-compatible TX/RX pins on the same controller. UART0 is reserved when using GPIO UART transport. The 1-Wire bus requires an external pull-up. PWM outputs share hardware slices, so simultaneous tones must use compatible frequencies. The stepper output uses PIO for pulse timing and connects to an external step/dir driver. Encoder and frequency measurements use PIO during the requested sampling window. Encoder resolution is one count per A rising edge, with polarity determined by the B input. These measurements cover the requested window only. Install updated Pico firmware before using the new operations.

For a plugin that supports direct Raspberry Pi connections as well as an interface such as Pico, use `HardwareProtocols` from `backend.plugins.sdk`. Construct it in `open_device`, pass the terminal-to-BCM mapping when connected directly, call `exchange` with the same terminal IDs and request objects, and call `close` from the plugin's close hook. A remote connection automatically uses `context.access`.

```python
from backend.plugins.sdk import HardwareProtocols

protocols = HardwareProtocols(context, dict(zip(("TX", "RX"), context.pins)),
                              uart_path="/dev/serial0")
result = protocols.exchange("uart_transfer", {
    "TX": {"baudrate": 9600, "data": [1, 2], "length": 2}, "RX": None,
})
```

Direct connections use Linux drivers and must claim the selected GPIOs and OS resource paths in the plugin manifest or resolve hook. UART uses `uart_path` (for example `/dev/serial0`), 1-Wire uses `onewire_master` (for example `/sys/bus/w1/devices/w1_bus_master1`), and IR uses `ir_path` (a transmit-capable `/dev/lircN`). Enable the corresponding kernel interfaces and grant the service access. Tone uses a variable-frequency GPIO Zero PWM output and step/dir uses finite lgpio pulse trains. Their achievable timing depends on the Linux GPIO driver. Hardware quadrature and frequency readings require a configured Linux Generic Counter device; pass its count attribute path as `counter_path`. The Raspberry Pi GPIO header does not expose a general-purpose hardware quadrature counter on every model. A Pico can provide these hardware counts independently of the host.

Third-party providers can declare additional capabilities. Consumer plugins use the same capability names and agree on the value and result formats. For Pico-specific capabilities, ship a MicroPython module with the consumer plugin and install it on the target Pico over USB. See [Extend a Pico](plugin-protocol-v2.md#extend-a-pico).

See the [analog input consumer](../backend/plugins/hardware/analog_input/plugin.py) and the [display consumer](https://github.com/esparham/PinPilot-Plugins/blob/main/plugins/hardware/led_char_display/plugin.py).
