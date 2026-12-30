# Hardware

Use **Hardware** to assign devices to GPIO, configure buses, and inspect live inputs and outputs. A device's selected plugin supplies its pin roles, settings, and actions.

![Pin studio board map with available and occupied GPIO sockets](../../../public/help-images/hardware.png)

*Pin studio shows the pin map for the selected board profile.*

## Choose the board and pins

Open **Settings → Board** and check **Board profile** first. Match the physical board if you are wiring hardware. **BCM** is the GPIO identifier PinPilot uses, while the physical number is the position on the connector. On a 40-pin Raspberry Pi header, BCM 17 is physical pin 11. The pin map marks power, ground, reserved pins, and pins already in use.

For a real Pi, power down before changing wiring. Verify the device's supply and logic voltage and connect its ground. A typical LED needs a series resistor. Use the component's wiring instructions and appropriate drivers for motors or other loads.

## Add or change a device

1. In **Pin studio**, select an available GPIO socket. Choose the component type in the picker.
2. Name the device, reselect the pin if changing the component type cleared it, and fill in any remaining pin roles and options. For example, a button's pull-up option determines how the input is wired and interpreted.
3. Select **Add component**. The assigned pins should appear occupied and the device card should show its current state.
4. Open **Edit** to adjust the configuration. Before removing a device or changing its settings, review automations and recordings that use it.

If a component requires several pins, assign each role explicitly. Selecting a used socket helps locate the device occupying it. The **Connection tree** shows which components attach to the host or to an interface. Select an interface to see its upstream connection and pinout.

## Add a hardware interface

Install optional packages such as MCP3008, PCA9685, L293D, or ULN2003 from [Marketplace](plugins.md#install-from-marketplace). In **Hardware**, select **Add hardware interface** and configure the board or chip. PinPilot includes the 74HC595 and Pico interfaces. Use [Pico MQTT setup](https://github.com/esparham/PinPilot/blob/main/docs/PICO_MQTT.md) to provision a wireless Pico. When adding a device, select the interface under **Connected through** and map its terminals. To read a single MCP3008 channel, add an **Analog input** and map it to one of CH0–CH7.

### Install a Pico extension

Some plugins include a module that adds a capability to the Pico. When adding the plugin's device, select your Pico under **Connected through**. If PinPilot asks for a firmware update, edit the Pico interface and run **Install firmware** over USB, then return to the device form.

If the form offers **Install Pico extension**, connect the selected Pico to the server by USB and confirm the installation. For a Pico using GPIO UART or MQTT, set its **Firmware USB path** in the Pico interface settings. The Pico briefly restarts. When the check finishes, map the device's terminals and save. A Pico with built-in support for addressable LED data can use the LED plugin immediately.

## Test inputs and outputs

Use the controls on the device card where available. Switch an LED on or off and verify the corresponding state. In mock mode, hold **Test** on a button to simulate a press or use **Simulate motion** and **Clear simulated motion** on a motion sensor. In real mode, actuate the physical input. An input may publish a state value, emit an event for Automations, or do both.

Enable **Live** on a pin map to inspect signals. Pin details distinguish measured readings, cached readings, and commanded output states when the interface provides them. For a DHT11 or DHT22 attached to a Pico, first run **Read sensor** to initialize the data pin. The pin map shows the sampled **HIGH** or **LOW** level. The sensor action returns temperature and humidity. If the pin level is missing on a Pico running older PinPilot firmware, use **Install firmware** on the Pico interface.

The **Servo** plugin provides **Set position** and **Set angle** controls. Configure the pulse widths and angle limits for your servo. Both controls use this calibration.

For recordable device outputs, open [Output history](history.md). Device actions and events are also listed in the [Plugins](plugins.md) catalog.

## Work with I2C and SPI

Enable the relevant interface on the host and verify the PinPilot service user can access its Linux device node. On Raspberry Pi, use the **Interfaces** tab under [Settings → Board](settings.md#raspberry-pi-settings). Select the matching plugin and use the bus and address or chip select from the peripheral's documentation. I²C devices can share the standard bus at distinct addresses. SPI peripherals on a shared bus need distinct chip selects. Start with a documented, safe read before writing to a register.

If a device is unavailable, check the board profile, the pin or bus claims, host permissions, and wiring. Mock mode can help verify configuration and workflow bindings. Verify actual reads, wiring, electrical behavior, and driver access on the Pi.
