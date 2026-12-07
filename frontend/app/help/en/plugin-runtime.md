# Plugin hardware, polling, and panels

Use the [Plugin development](plugin-development.md) chapter for the editor and installation flow. This chapter covers the runtime hooks used by hardware plugins and by data sources that collect readings or provide a custom interface.

## Open and close a device

PinPilot calls `open_device(kind, options, context)` to create a device instance. A package that declares several device kinds can pick an implementation based on `kind`. Keep driver handles and mutable device state on the instance so separate devices can work independently. Open the driver inside `open_device()` or the class constructor so importing the package and resolving its descriptor can work before any device has been opened.

The context provides these properties and methods.

- `context.instance_id` identifies the device instance.
- `context.pins` contains the selected BCM pins in the order of `pin_roles`.
- `context.resources` contains the resolved claims declared by the device.
- `context.mock` indicates simulated operation. Use it to choose mock readings or simulated output with drivers that access the hardware directly.
- `context.publish(values)`, `context.publish_reading(values)`, and `context.emit(name, payload)` send state, historical readings, and events respectively.

Provide `close()` if the device holds a driver, connection, file, or background task. Stop background work and release handles when the device closes. Keep calls short and use timeouts for external I/O. A worker call normally has a 15-second response limit. PinPilot reports interrupted calls and can reopen devices from saved settings. Independent devices in a package can receive calls concurrently.

## Declare GPIO and bus resources

Use `category: "hardware"` for a device that belongs under **Hardware**. Choose a direction such as `input`, `output`, `sensor`, or `bus`, and an interface such as `gpio`, `i2c`, or `spi`. Declare one `pin_roles` entry for each selectable pin. For example, `"pin_roles": ["digital_in", "digital_out"]` gives the driver its input as `context.pins[0]` and output as `context.pins[1]`.

The [pin role reference](plugin-reference.md#pin-roles) lists every `PinRole` value, the standard BCM assignments, and the extra names available in the Hardware pin picker.

For a device with a fixed bus endpoint or extra resources, declare a `resources` array in its descriptor. If an address or channel comes from a saved option, return the claims from `resolve()` so PinPilot can check the selected configuration. These examples show individual claims.

- `{"type": "gpio", "pin": 17}` reserves a fixed BCM pin. Declare user-selected pins through `pin_roles`.
- `{"type": "i2c", "bus": 1, "address": 32}` reserves an I²C address. Devices can share the bus at distinct addresses. Use decimal `32` in JSON for hexadecimal `0x20`.
- `{"type": "spi", "bus": 0, "chip_select": 1}` reserves an SPI chip select.
- `{"type": "os", "path": "/dev/ttyUSB0"}` reserves an operating-system resource by absolute path.

PinPilot checks pin availability and claims when it opens installed devices. Choose pins and buses supported by your board and ensure the service account can open the OS driver. See [Hardware](hardware.md) for board and wiring guidance. The protocol reference covers alternate bus lines and exclusive pins. [V2 resource claims](https://github.com/esparham/PinPilot/blob/main/docs/plugin-protocol-v2.md#python-hooks)

## Test the GPIO template

1. Open **Plugins → Develop plugins** and choose **New GPIO plugin**. The template declares a Boolean `initial` option, an `enabled` output, the `set` action, and an `output_set` event.
2. Enter `17` in **BCM pins in signal order** and `{"initial": false}` in **Device options (JSON)**.
3. Choose **Open device** and select **Run mock test**. The published state contains `{"enabled": false}`.
4. Choose **Run action → Set output** and enter `{"enabled": true}` as the parameters. The result and published state contain `{"enabled": true}`. The event list includes `output_set`.
5. Choose **Poll once** to inspect the initial value on a fresh instance. It reports `{"enabled": false}` again because the action ran on a different test instance.

The template uses `context.mock` to skip opening its physical GPIO output during the mock test. On a Pi, install the package, add the device in **Hardware**, select an available pin, and use its action with the intended peripheral connected. Use the board's normal controls and reservations for this check. Read [Diagnose plugin failures](plugin-development.md#upgrade-and-troubleshoot) if the installed device and simulated test behave differently.

## Publish current values and record readings

Choose the update mechanism that fits the source.

- **Poll on an interval.** Set `poll_interval_ms` from 100 to 3,600,000 in the descriptor and implement `poll()` to return a mapping of declared outputs. Use `0` for manual or push-only devices. **Poll once** can call the method directly in the editor even when the regular interval is disabled.
- **Push current state.** Call `context.publish(values)` when a device reads new values or an output changes. PinPilot stores the current snapshot and emits `value_changed` after the initial snapshot when a later one changes.
- **Record each reading.** Declare `"history_mode": "published"` on the output and call `context.publish_reading(values)` for that reading. Include only ports that produced a reading. Repeated values can still produce samples. Enable recording in [Output history](history.md).
- **Trigger on a specific occurrence.** Use `context.emit(name, payload)` for declared events such as a button press or a completed measurement. Use a typed action result when the value should be available directly to the caller. See [Plugin fields, actions, and events](plugin-capabilities.md).

The following example assumes a driver with a `read_temperature()` method, an output called `temperature` with `history_mode: "published"`, and an instance that stores its driver and context. Returning the reading from `poll()` refreshes current state. Calling `publish_reading()` makes the measurement available for recording when the installed device runs.

```python
def poll(self):
    value = 21.5 if self.context.mock else self.driver.read_temperature()
    reading = {"temperature": value}
    self.context.publish_reading(reading)
    return reading
```

The mock test panel shows a run's result, state, and events. It uses a temporary instance, so it leaves the installed device's history alone. A **Run step** test in Automations discards draft action publications to history. Run a published workflow or use the installed device to verify production recording.

## Provide a setup preview

Use a preview when a user needs to sample a device configuration before saving it. Add `"preview": true` to the device descriptor and implement the module-level `preview(kind, options)` function. PinPilot passes resolved device options and returns the sample to the setup UI.

For the message source, the preview can be as simple as this function.

```python
def preview(kind, options):
    return {"message": options["message"]}
```

The preview runs apart from an installed device instance and receives no `context`. It can perform real I/O, so keep its operation bounded and appropriate for a setup preview. The editor's **Open device**, **Run action**, and **Poll once** operations exercise device hooks. Try the setup preview from the installed plugin's add-device or edit-device form.

## Add a custom panel

PinPilot generates input fields and action controls from the manifest. Add a custom panel when the device needs a different setup or live view. Store the files under `web/` and set `panels.setup` or `panels.live` in the device descriptor. Paths in `panels` are relative to `web/`. For a live view of the message source, add this property to the device object in `plugin.json`.

```json
{
  "panels": { "live": "live.html" }
}
```

Add the following file as `web/live.html`. The button runs the message source's declared `read` action and the panel displays the live `message` port.

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>Message device</title>
<button type="button" id="read">Read message</button>
<output id="message" aria-live="polite"></output>
<script>
  const message = document.querySelector('#message')
  document.querySelector('#read').addEventListener('click', () => {
    parent.postMessage({
      protocol: 2,
      type: 'action',
      id: 'read-message',
      action: 'read',
      parameters: {},
    }, '*')
  })
  window.addEventListener('message', event => {
    if (event.source !== parent || event.data?.protocol !== 2) return
    const { type, state, result } = event.data
    if (type === 'state') message.textContent = state?.ports?.message ?? ''
    if (type === 'actionResult') message.textContent = result?.message ?? ''
    if (type === 'error') message.textContent = event.data.message
  })
</script>
</html>
```

A setup panel receives `init` with the device kind and public options. It sends a `draft` message with replacement options or `invalidDraft` when the form cannot be saved. It can request a `preview` and handle `previewResult` or `error`. The host saves the configuration.

Panels run in sandboxed iframes. Communicate with the parent through the v2 message contract and keep payloads JSON-compatible. The host scopes actions to the panel's device. Use the protocol reference for the complete message shapes. [V2 panel messages](https://github.com/esparham/PinPilot/blob/main/docs/plugin-protocol-v2.md#panel-messages)

## Package dependencies and publish an update

Use a root-level `requirements.txt` for Python dependencies. Add helper modules and panel assets to the same draft or ZIP. Install the package on a disposable instance to check that the dependencies and OS drivers are available to the service account. An editor test uses the host's existing Python dependencies.

Keep `plugin_id`, each published device `kind`, and existing action, event, and output identifiers stable. Increase `version` and test with saved settings and a workflow that already uses the older package. Add new capabilities without changing existing result shapes unless the upgrade includes a plan to update those bindings.

Use [Plugin development](plugin-development.md#package-and-validate) to export and validate the ZIP. Install a replacement using the same plugin ID. PinPilot checks the candidate against configured devices and restores the previous package's device instances if opening the replacement fails.
