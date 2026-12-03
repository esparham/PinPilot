# PinPilot device plugins

Each built-in plugin has its own folder under `hardware/` or `data_sources/`, such as `hardware/led/`. PinPilot discovers `plugin.py` declarations and runs them through the bundled v2 adapter. A folder with `plugin.json`, such as `data_sources/file_reader/`, uses the [v2 package format](../../docs/plugin-protocol-v2.md). Shared GPIO Zero helpers live in `gpiozero_factory.py`.

Third-party plugins can be installed and removed from **Plugins** or placed in the user plugin directory.

The user plugin directory defaults to the `plugins` folder beside the SQLite database. Set `PINPILOT_PLUGIN_DIR` to use a different location. The systemd deployment stores it under `/var/lib/pinpilot/plugins` with the database.

Each third-party `.py` file must export one `PLUGIN` describing exactly one device:

```python
from gpiozero import PWMLED
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, action, option

class StatusLED:
    def __init__(self, pin, initial_value):
        self.led = PWMLED(pin, initial_value=initial_value)

    def pinpilot_action(self, name, parameters):
        if name == "on": self.led.on()
        elif name == "off": self.led.off()
        elif name == "toggle": self.led.toggle()
        elif name == "set_brightness": self.led.value = float(parameters["brightness"])
        else: raise ValueError(f"Unsupported LED action: {name}")

    def pinpilot_state(self):
        return {"value": float(self.led.value)}

    def close(self):
        self.led.close()

def create_status_led(*, pins, options, on_event):
    return StatusLED(pins[0], float(options.get("initial_value", 0)))

PLUGIN = DevicePlugin(
    plugin_id="example-status-led",
    name="Example status LED",
    version="1.0.0",
    devices=(DeviceDefinition(
        kind="example_status_led",
        name="Status LED",
        direction=DeviceDirection.OUTPUT,
        interface=DeviceInterface.GPIO,
        pins=1,
        pin_roles=(PinRole.DIGITAL,),
        description="A dimmable status LED.",
        options_schema=(option("initial_value", "Initial brightness", FieldType.NUMBER, 0, min=0, max=1),),
        pin_constraints={},
        actions=(
            action("on", "Turn on"),
            action("off", "Turn off"),
            action("toggle", "Toggle"),
            action("set_brightness", "Set brightness", (option("brightness", "Brightness", FieldType.NUMBER, 0.5, min=0, max=1),)),
        ),
        factory=create_status_led,
    ),),
)
```

Use `DeviceInterface` for standard interfaces such as `DeviceInterface.PWM_GPIO` and `DeviceInterface.I2C`. Custom interface labels can still be strings.

Use `DeviceDirection` for the device's role. `SOURCE` places the device under Sources. The other supported roles are `INPUT`, `OUTPUT`, `SENSOR`, `BUS`, and `BIDIRECTIONAL`.

The factory receives ordered BCM `pins`, an `options` mapping, and `on_event(event_name)`, which returns a callback for that event. The created runtime object can implement:

- `pinpilot_action(name, parameters)` for the actions declared in `actions`.
- `pinpilot_state()` to return a JSON-serializable current state. PinPilot polls this state and publishes changes over Socket.IO.
- `close()` to release bus handles, worker threads, or other resources.

Declare `events` with stable names and labels. Attach the callbacks returned by `on_event(name)` to the physical event source; emitted event names can be selected by the automation builder. Declare `actions` with a name, label, and optional `parameters`; PinPilot exposes those as controls and connection targets, then calls `pinpilot_action` on the runtime instance. This is how a button plugin can drive an LED, and how a text action can write to an LCD. Metadata declarations describe the UI and wiring contract, while the plugin's Python runtime implements the actual hardware behavior.

Use `FieldType` for option, action parameter, and output types in Python. Use `PinRole` for standard GPIO roles such as `PinRole.DIGITAL` and `PinRole.SPI_MOSI`. Custom pin labels and existing string declarations are still accepted. JSON manifests use the corresponding string values, such as `"number"` and `"spi_mosi"`. `pin_roles` declares one role per GPIO, and `pin_constraints` can require a fixed route such as `{"fixed_bcm": [2, 3]}`. Keep `plugin_id` and device `kind` unique.

`option()` and `output()` return a `FieldSpec`. A Python type checker can check keys in inline field dictionaries and keyword arguments passed to `option()`. Use a shared string constant when a plugin declares an action, event, or output name and references it again at runtime.

`hardware/examples/lcd1602_i2c.py` is a plugin example for a 16×2 HD44780 LCD with a PCF8574 I²C backpack. It uses the `smbus2` dependency already included with PinPilot, so it does not need RPLCD. It declares bus/address/backlight setup options, reserves the standard I²C pins, and exposes `Write text` and `Set backlight` actions for the hardware page and automation connections. Upload the `.py` file in Plugins. The driver assumes the common PCF8574 mapping P0=RS, P1=RW, P2=Enable, P3=backlight, P4–P7=D4–D7; some backpack boards use different mappings.

Plugin source is trusted Python code. It runs inside the PinPilot service with the service account's permissions. The panel validates and loads the module but does not sandbox it. A plugin cannot be uninstalled while its devices remain configured. Plugin changes take effect immediately without restarting the service.

## Data sources and signal connections

A plugin can provide values, events, and actions. PinPilot calls the runtime methods; declarations alone do not implement device behavior.

- `outputs` declares named, typed value ports. Supported types are `boolean`, `number`, `integer`, `text`, and `json`.
- `pinpilot_state()` returns a mapping whose keys match those port names. PinPilot polls at `poll_interval_ms`, updates live state, and emits the standard `value_changed` event when the mapping changes. `value_changed` is added automatically when outputs are declared.
- `events` declares triggers such as `pressed`, `motion`, or `value_changed`. The plugin must attach `on_event("event_name")` to its GPIO callback, or provide data outputs for PinPilot's polling loop to detect changes.
- `actions` declares commands and their typed parameters. PinPilot calls `pinpilot_action(name, parameters)` when a user or automation invokes one.

For example, connect `System clock source.hour` to an action parameter on a plugin that accepts an integer; connect `HTTP / JSON source.selected_value` to a text parameter to pass a scalar as text or a JSON object as serialized JSON. `json` outputs can bind to any action parameter and are converted at runtime; invalid or missing values are reported in the service log. Integer outputs can bind to number parameters. Bindings are selected in **Automations → Value source**; fixed parameter values remain available by choosing “Use a fixed value.”

Pinless data sources declare `pins=0`, `direction=DeviceDirection.SOURCE`, and `interface=DeviceInterface.VIRTUAL`. They are added from **Hardware → Data sources** and do not reserve GPIO. Built-in examples include system clock, Linux CPU temperature, and an HTTP request source. Before saving an HTTP source, use **Test request** to inspect the response and choose a JSON path. Paths support object properties, array indexes, and wildcards such as `$.results[*].temperature`. A safe transform can convert values to text, number, integer, or boolean, count items, select the first/last item, join text, or aggregate numeric arrays (sum, average, min, max). The HTTP request source supports GET, POST, PUT, PATCH, and DELETE; custom headers and query parameters; JSON bodies; bearer, basic, and API key authentication; and configurable timeout and polling interval. It exposes selected value, HTTP status, success, and error ports. The overview card shows a compact status summary; response data is inspected in the source editor. The source caches requests at the configured interval; `poll_interval_ms` controls how often PinPilot checks the source for changes.

This contract also supports bridges between devices: an input plugin emits events or values, an output plugin accepts actions, and the automation layer connects them. A plugin that only declares metadata but does not implement the corresponding runtime method will show up in the UI but will not perform I/O.
