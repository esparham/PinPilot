# Plugin declaration reference

Use this chapter to look up the predefined values for `plugin.json` and the Python declarations used by bundled drivers. For a working example, start with [Plugin development](plugin-development.md).

## Device categories, directions, and interfaces

Set `category` to `hardware` for board integrations or `source` for data sources. A data source always has direction `source`. A hardware declaration defaults to `bidirectional` when `direction` is omitted.

`DeviceDirection` defines `input`, `output`, `sensor`, `bus`, `source`, and `bidirectional`. Choose the value that describes the device's behavior. Direction affects how PinPilot groups devices and which controls it can offer.

`DeviceInterface` defines these standard identifiers:

- `gpio` for general GPIO.
- `pwm_gpio` for a PWM-based GPIO interface.
- `i2c` and `spi` for the corresponding buses.
- `virtual` for software integrations.

If you omit `interface`, a package uses `gpio` when it declares pin roles and `virtual` otherwise. A manifest can supply a custom interface string. The interface describes the device in the catalog. Use pin roles and resource claims to tell PinPilot which connections to validate and reserve.

## Pin roles

In `plugin.json`, put the role strings in a `pin_roles` array in the order the driver expects. In a bundled Python declaration, use the corresponding `PinRole` members or supported string labels. The BCM numbers below are PinPilot's standard routes on the Raspberry Pi 40-pin header. Available pins depend on the selected board and driver.

- `digital` (`PinRole.DIGITAL`) accepts an available GPIO line.
- `software_pwm` (`PinRole.SOFTWARE_PWM`) selects a GPIO line that supports software PWM with the active driver.
- `i2c_sda` (`PinRole.I2C_SDA`) and `i2c_scl` (`PinRole.I2C_SCL`) use BCM 2 and 3.
- `spi_mosi` (`PinRole.SPI_MOSI`), `spi_miso` (`PinRole.SPI_MISO`), and `spi_sclk` (`PinRole.SPI_SCLK`) use BCM 10, 9, and 11.
- `spi_ce0` (`PinRole.SPI_CE0`) uses BCM 8.
- `uart_tx` (`PinRole.UART_TX`) and `uart_rx` (`PinRole.UART_RX`) use BCM 14 and 15.

The Hardware pin picker also understands the role strings `digital_in`, `digital_out`, `spi_ce1` (BCM 7), and `hardware_pwm` (BCM 12, 13, 18, or 19). These labels filter the picker. The backend enforces routing for the routed `PinRole` members listed above. Drivers still configure input, output, or PWM behavior themselves.

For example, `"pin_roles": ["digital_in", "software_pwm"]` gives the driver two ordered entries in `context.pins`. Use `resources` for fixed or shared connections that the author chooses. Avoid claiming the same user-selected pin through both the picker and a resource.

## Field types

Use these types in a v2 manifest or a `resolve()` override. The Python enum names are shown for cross-reference.

- `boolean` (`BOOLEAN`) accepts JSON `true` or `false`.
- `integer` (`INTEGER`) accepts a whole number. `number` (`NUMBER`) accepts a finite integer or decimal.
- `text` (`TEXT`) and `string` (`STRING`) both accept a string. Prefer `text` for new options.
- `array` (`ARRAY`) accepts an array and can validate each element using `items`.
- `object` (`OBJECT`) accepts an object and can validate named entries using `fields`.
- `json` (`JSON`) accepts any JSON-compatible value.
- `secret` (`SECRET`) accepts a string and is used for private settings. Secret options are omitted from public options and have no manifest default.

`FieldType` also includes the bundled declaration names `select` (`SELECT`), `radio` (`RADIO`), `multiselect` (`MULTISELECT`), `text_list` (`TEXT_LIST`), `number_list` (`NUMBER_LIST`), and `code` (`CODE`). The v2 manifest validator rejects those six names. For a choice, use a supported type with `options`. For a list, use `array` with a typed `items` schema. For the JavaScript editor, use `type: "text"` and `editor: "javascript"`.

## Field options and modifiers

`FieldSpec` requires `name` and `type`. A nested array item uses a `FieldValueSpec` and needs `type` without a separate name. These properties affect validation or how PinPilot presents a field.

- `label` names the field in the UI. `help` supplies explanatory text. `unit` labels a measurement, such as `°C` on an output.
- `default` supplies a value when the field is omitted. `required` requires a value and rejects an empty required text field. Action parameters default to required when they have no default. `nullable` allows an explicit JSON `null`.
- `min` and `max` constrain numeric values. `step` sets the increment on generated numeric inputs.
- `options` lists allowed `value` and `label` pairs. Each value should match the field's type.
- `show_if` specifies a sibling `field` and the value it must `equals`. `fields` describes a nested object, and `items` describes each entry of an array.
- `multiline` requests a larger text input in device setup. `raw_text` lets the generated setup JSON editor retain text that cannot be parsed as JSON. The declared type still has to accept the resulting value.
- `workflow_only` on an action result field keeps the field in workflow results and omits it from the completion event. `history_mode` on an output selects `sampled` or `published` history.

Other names in `FieldOptions` are context-specific. `bind_entries` and `entry_label` describe structured entry controls used by some workflow inputs. `saved_credential` selects a stored credential in the UI. The selected ID needs a consumer that knows how to resolve it. `placeholder`, `language`, and `pattern` are declaration metadata. The generic v2 validator applies type, range, and choice checks. Validate any required text pattern in your plugin.

## Action and event properties

`ActionSpec` and `EventSpec` both require `name` and `label`.

- An action's `parameters` describes its input fields and `result` describes its output fields. An event's `payload` describes the data exposed to the trigger.
- `dynamic_result` permits additional keys in a declared action result. `publish_result` also updates an installed device's live state from the action's result. Declare the expected outputs in the device contract.
- `inspection_only` marks inspection actions, such as the built-in result viewer action, and suppresses completion dispatch. `edit_source` lets the Automations editor expose the source's setup from an action step. Use the basic `parameters` and `result` contract for ordinary plugin actions.

PinPilot generates `value_changed` for devices with outputs and `completed_<action>` for declared action results. Use separate names for custom events so they do not collide with generated declarations. See [Plugin fields, actions, and events](plugin-capabilities.md#trigger-a-workflow-from-the-plugin) for an example.

## Resource claims and runtime SDK

`ResourceClaim` in `backend.plugins.sdk` accepts four claim shapes.

- `gpio` uses `pin` for an exclusive fixed BCM line.
- `i2c` uses `bus` and `address` for a bus endpoint.
- `spi` uses `bus` and `chip_select` for a bus endpoint.
- `os` uses an absolute `path` and can include a list of associated `pins`.

The bus claims can also contain `lines` for shared signal pins and `exclusive` for dedicated pins. The driver still needs to open the corresponding hardware interface.

The SDK defines `ResolveOverrides` for `outputs`, `actions`, `events`, `resources`, and `poll_interval_ms` returned by `resolve()`. `Context` supplies `instance_id`, `pins`, `resources`, `mock`, `publish()`, `emit()`, and `publish_reading()`. `publish_status()` is used by bundled devices. See [Plugin hardware, polling, and panels](plugin-runtime.md) for how to use these hooks.

## Bundled declarations and v2 manifests

Built-in Python drivers can export a `DevicePlugin` with `plugin_id`, `name`, `version`, and `devices`. Each device is a `DeviceDefinition` with its own `kind`, display `name`, and catalog `description`. The helpers `option()`, `output()`, `action()`, and `event()` build those Python declarations. For an installable v2 package, declare the devices in `plugin.json` and export `open_device()` from the Python entry file. The manifest's `description` is optional.

- The manifest uses `options` where `DeviceDefinition` uses `options_schema`. PinPilot computes the manifest device's pin count from `pin_roles`.
- `factory`, `pin_constraints` such as `fixed_bcm`, `icon`, and `setup_editor` are attributes of bundled Python declarations. For a v2 package, use `open_device()` to create the instance, resources to declare fixed connections, and `panels` for custom UI.
- `preview`, `panels`, and `poll_interval_ms` configure setup sampling, custom UI, and periodic polling. The [runtime guide](plugin-runtime.md) shows how the corresponding hooks work.
- A v2 package declares `protocol` as `2` at the package level. PinPilot populates the device's `protocol` and `bundled` values in the catalog.

For the full set of package fields, identifiers, and wire messages, see the protocol reference. [V2 plugin protocol](https://github.com/esparham/PinPilot/blob/main/docs/plugin-protocol-v2.md)
