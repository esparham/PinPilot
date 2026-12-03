# Plugin manifests

A PinPilot plugin can be a JSON document instead of a Python module. You describe a
device — what it reads, what it publishes, which pins it uses — and PinPilot compiles
that description into the same `DevicePlugin` / `DeviceDefinition` objects a Python
plugin produces. Everything downstream (the hardware page, the source gallery,
and automations) treats the two identically.

Write a `*.json` file using the format below, then use **Install a plugin file**
on the Plugins page. You can also place the file in the plugin directory, where
PinPilot discovers it on the next start.

## Where manifests live

```
<PINPILOT_PLUGIN_DIR>/*.json
```

`PINPILOT_PLUGIN_DIR` defaults to `backend/data/plugins`. Manifests sit beside
`plugin_*.py` files and are discovered the same way. `metadata_overrides.json` is
reserved and skipped.

The file name does not have to match `plugin_id`, but keeping them equal makes the
plugin list easier to read.

## Shape

```json
{
  "manifest_version": 1,
  "plugin_id": "acme-weather",
  "name": "Acme weather",
  "version": "1.0.0",
  "author": "optional",
  "description": "optional",
  "devices": [ { ... } ]
}
```

| Field | Required | Notes |
| --- | --- | --- |
| `manifest_version` | no | Must be `1`. Defaults to `1`. |
| `plugin_id` | yes | Lowercase letters, digits, dots and dashes. Must be unique across all plugins. |
| `name` | no | Display name. Defaults to `plugin_id`. |
| `version` | no | Defaults to `1.0.0`. |
| `author` | no | Omitted from the saved file when blank. |
| `description` | no | Omitted when blank. |
| `devices` | yes | 1 to 32 device definitions. |

A plugin can hold several devices — one manifest can ship a sensor and the relay
that goes with it.

## Device: `type: "source"`

A source pulls data from outside and publishes named ports. It uses no GPIO pins.

```json
{
  "kind": "acme_weather",
  "type": "source",
  "name": "Acme weather station",
  "description": "Polls a local station file.",
  "options": [
    { "name": "path", "label": "Station file", "type": "text",
      "default": "/var/lib/station.json" }
  ],
  "outputs": [
    { "name": "temp", "label": "Temperature", "type": "number", "unit": "C" },
    { "name": "humidity", "label": "Humidity", "type": "number" },
    { "name": "station", "label": "Station", "type": "text" }
  ],
  "poll_interval_ms": 1000,
  "fetch": { "transport": "file", "path": "{{path}}" },
  "extract": {
    "fields": [
      { "name": "temp", "path": "temperature", "type": "number", "unit": "C" },
      { "name": "humidity", "path": "humidity", "type": "number" },
      { "name": "station", "path": "station", "type": "text" }
    ]
  }
}
```

`kind` is the identifier automations and the API use. It must be a valid Python-style
identifier and unique across all plugins.

### `fetch`

| `transport` | Fields |
| --- | --- |
| `http` | `url` (required, `http://`/`https://` or a `{{option}}` template), `method` (default `GET`), `headers`, `query`, `body`, `auth`, `timeout_seconds` (1–60, default 5) |
| `command` | `command` (array of arguments, or one string), `timeout_seconds` (1–120, default 10), `cwd` |
| `file` | `path` |
| `static` | `value` — a fixed payload, useful for testing a mapping |
| `script` | `python` (required, the module body), `timeout_seconds` (1–60, default 5) |

`script` is the transport for a source that *generates* its data instead of
fetching it — the manifest equivalent of a Python source like the system clock.
Nothing is read from the network, the disk or a command: your code runs and
whatever dict it returns becomes the ports.

**Paste a whole plugin module.** The script is executed as a module body, so the
fastest path is to copy a `plugin_*.py` file in verbatim. PinPilot finds
`PLUGIN`, calls the device's `factory(pins=[], options=..., on_event=...)`, and
reads `pinpilot_state()`:

```python
from datetime import datetime
from backend.plugins.base import DeviceDefinition, DevicePlugin, output, option

class ClockSource:
    def __init__(self, options):
        self.timezone = options.get("timezone", "local")

    def pinpilot_state(self):
        now = datetime.now().astimezone()
        if self.timezone == "utc":
            from datetime import timezone
            now = datetime.now(timezone.utc)
        return {"iso_time": now.isoformat(timespec="seconds"), "hour": now.hour}

def create_clock(*, pins, options, on_event):
    return ClockSource(options)

PLUGIN = DevicePlugin(
    plugin_id="pinpilot-system-clock", name="System clock source", version="1.0.0",
    devices=(DeviceDefinition(
        kind="system_clock", name="System clock", direction="source",
        interface="virtual", pins=0, description="Local or UTC clock.",
        options_schema=(option("timezone", "Timezone", "text", "local"),),
        outputs=(output("iso_time", "ISO timestamp", "text"),
                 output("hour", "Hour", "integer")),
        poll_interval_ms=1000, factory=create_clock,
    ),),
)
```

`from backend.plugins.base import ...` works because the script runs with the
app's own import path. Anything else importable is available too — `datetime`,
`zoneinfo`, `socket`, `platform`.

**The short form.** A bare function is enough when you do not need the plugin
wrapper. Define `pinpilot_state(options)` and return a dict:

```python
def pinpilot_state(options):
    return {"hour": 12, "label": "noon"}
```

Either way the code runs in a child process with a wall-clock limit, so an
accidental `while True` fails with a clear error instead of wedging the service.
A script can publish all keys it returns by omitting `outputs`. When it declares
`outputs`, it publishes only the declared keys.

`auth` takes `{"type": "none" | "bearer" | "basic" | "api_key"}` plus `token`,
`username`/`password`, or `header`/`value` as appropriate.

Any string in `fetch` may contain `{{option_name}}`, which is replaced with the value
the user set when they added the device. That is how one manifest serves many
endpoints.

### `extract`

Three ways to turn a payload into ports, and you can combine them:

- `path` — narrow the payload first, e.g. `data.readings`.
- `fields` — map payload fields to ports. Each entry is
  `{name, path, type, unit?, reduce?, label?}`. `reduce` collapses an array:
  `first`, `last`, `sum`, `average`, `min`, `max`, `count`, `join`.
- `js` — a JavaScript transform, `function transform(response) { return {...} }`,
  run in the same sandboxed engine the HTTP source uses.

`decode` is `json`, `text` or `auto` (default `auto`).

A source needs at least one mapping or a transform, or it has nothing to publish.

## Device: `type: "gpio"`

A GPIO device wraps one gpiozero driver class on real pins.

```json
{
  "kind": "acme_relay",
  "type": "gpio",
  "direction": "output",
  "name": "Acme relay",
  "gpio": {
    "driver": "LED",
    "pins": { "count": 1, "roles": ["signal"] }
  },
  "outputs": [ { "name": "on", "label": "On", "type": "boolean", "read": "is_lit" } ],
  "actions": [
    { "name": "on", "label": "Turn on", "call": "on" },
    { "name": "off", "label": "Turn off", "call": "off" }
  ]
}
```

`gpio.driver` must be a class PinPilot already knows. It is never imported by name
from the manifest — the driver table is an allowlist, so a manifest cannot reach
arbitrary code. See the [driver allowlist](../backend/plugins/manifest.py).

`pins.count` must equal the driver's pin count. `pins.roles` names those pins in the
order the driver expects them — `["signal"]`, or `["echo", "trigger"]` for a
`DistanceSensor`. `pins.fixed_bcm` pins the device to specific BCM numbers when the
driver only works on certain pins (I²C, SPI).

Pinless drivers (`CPUTemperature`, `LoadAverage`, `DiskUsage`, `PingServer`) take
zero pins and need no `pins` block.

### Custom devices: your own pins, no driver class

The allowlist covers the common parts, but plenty of hardware has no gpiozero
class — a three-pin rig, a relay with a feedback switch, your own traffic light.
For those, drop `gpio.driver` and declare `gpio.pins` instead. Each pin gets a
role and a primitive:

```json
{
  "kind": "acme_rig",
  "type": "gpio",
  "direction": "output",
  "name": "Acme rig",
  "gpio": {
    "pins": [
      { "role": "lamp",     "primitive": "pwm_output",     "label": "Lamp" },
      { "role": "relay",    "primitive": "digital_output", "label": "Relay" },
      { "role": "feedback", "primitive": "digital_input",  "label": "Feedback", "pull_up": true }
    ]
  },
  "outputs": [
    { "name": "lamp",     "label": "Lamp level", "type": "number",  "pin": "lamp" },
    { "name": "relay",    "label": "Relay",      "type": "boolean", "pin": "relay" },
    { "name": "feedback", "label": "Feedback",   "type": "boolean", "pin": "feedback" }
  ],
  "actions": [
    { "name": "lamp_on",  "label": "Lamp on",  "pin": "lamp", "call": "on" },
    { "name": "set_lamp", "label": "Set lamp", "pin": "lamp", "parameter": "level" },
    { "name": "relay_on", "label": "Relay on", "pin": "relay", "call": "on" }
  ]
}
```

Primitives are `digital_output`, `pwm_output`, `digital_input` and `button`. Each
pin may also carry `label`, `active_high`, `initial` (outputs), `pull_up` and
`bounce_time` (inputs and buttons). A custom device takes up to 32 pins, and
`gpio.fixed_bcm` still works if the wiring must land on specific BCM numbers.

Outputs and actions bind to a pin by `role` through `pin`. An action with `call`
invokes that method on the pin (`on`, `off`, `toggle`); an action with
`parameter` assigns the supplied value to the pin's `value`, which is how a PWM
level or a boolean is written. `parameter_type` is `number` by default.

Note that a custom device is still constrained by the allowlist's spirit: a
manifest names primitives, never an arbitrary Python class.

### `direction`

`input`, `output`, or `bidirectional`. Defaults to `output`.

### `actions`

An action calls a driver method, or assigns an attribute when it carries a `bind`:

```json
{ "name": "set_level", "label": "Set level", "call": "value", "bind": "level",
  "parameters": [ { "name": "level", "type": "number" } ] }
```

`call: "on"` with no parameters calls `driver.on()`. `call: "value"` with a bound
parameter assigns `driver.value = level`. That covers both `LED.on()` and
`PWMLED.value = 0.5` without a Python file.

### `events`

Binds a driver callback attribute so automations can trigger on it:

```json
{ "name": "pressed", "label": "Pressed", "bind": "when_pressed" }
```

Allowed bindings: `when_pressed`, `when_released`, `when_activated`,
`when_deactivated`, `when_motion`, `when_no_motion`, `when_dark`, `when_light`,
`when_rotated`, `when_rotated_clockwise`, `when_rotated_counter_clockwise`.

### `gpio.options_args`

Passes a setup field straight into the driver constructor:

```json
"gpio": {
  "driver": "PWMLED",
  "pins": { "count": 1, "roles": ["signal"] },
  "options_args": { "initial": "initial_value" }
}
```

`"initial"` is the option name; `"initial_value"` is the constructor argument.

## Options and outputs

`options` are the fields a user fills in when adding the device. Types: `boolean`,
`number`, `integer`, `text`, `json`. Each may carry `default`, `label`, `placeholder`,
`help`, `required`, `min`, `max`, `step`, and `options` (a list of
`{value, label}` choices).

`outputs` are the typed values automations bind to. Types: `boolean`, `number`,
`integer`, `text`, `json`, `array`. A GPIO output's `read` names the driver attribute
to read (`value`, `is_lit`, `is_pressed`, `motion_detected`, `distance`, `steps`, …).

## Limits

| Limit | Value |
| --- | --- |
| File size | 512 KB |
| Devices per plugin | 32 |
| Options per device | 64 |
| Field mappings | 64 |
| Outputs | 64 |
| Actions | 64 |
| Events | 32 |

## Updating an installed manifest

Edit the JSON file and upload it through **Install a plugin file**. PinPilot
validates the file and updates the installed manifest with the same `plugin_id`.

## Worked example: an HTTP source

```json
{
  "manifest_version": 1,
  "plugin_id": "acme-weather",
  "name": "Acme weather",
  "version": "1.0.0",
  "devices": [
    {
      "kind": "acme_weather",
      "type": "source",
      "name": "Acme weather station",
      "options": [
        { "name": "url", "label": "Station URL", "type": "text",
          "default": "https://station.local/now" },
        { "name": "token", "label": "API token", "type": "text" }
      ],
      "outputs": [
        { "name": "temp", "label": "Temperature", "type": "number", "unit": "C" },
        { "name": "humidity", "label": "Humidity", "type": "number" }
      ],
      "poll_interval_ms": 5000,
      "fetch": {
        "transport": "http",
        "url": "{{url}}",
        "method": "GET",
        "auth": { "type": "bearer", "token": "{{token}}" },
        "timeout_seconds": 8
      },
      "extract": {
        "path": "observations.latest",
        "fields": [
          { "name": "temp", "path": "temperature_c", "type": "number", "unit": "C" },
          { "name": "humidity", "path": "relative_humidity", "type": "number" }
        ]
      }
    }
  ]
}
```

Add it, then on the Data sources page pick **Acme weather station**, paste the URL and
token, and it starts publishing `temp` and `humidity` on the interval you set.
