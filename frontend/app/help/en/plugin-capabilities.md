# Plugin fields, actions, and events

Start with [Plugin development](plugin-development.md) if you need to create a draft or install a package. This chapter explains how to turn values and Python methods into device settings, live outputs, actions, and workflow triggers.

Use the [Plugin declaration reference](plugin-reference.md#field-types) to look up all supported field types and modifiers and see which names are specific to bundled Python drivers.

## Choose where a value belongs

- **Options** are saved settings for each configured device. PinPilot passes them to `open_device(kind, options, context)`. Use them for a label, polling setting, or connection address that stays with the device.
- **Outputs** are the live values shown on a device and available as ports in Automations. Declare them in the manifest and publish them with `context.publish(values)` or return them from `poll()`.
- **Action parameters** are inputs for a single call. PinPilot passes them to `invoke(name, parameters)`. An automation can fill them with literal values or bind them from earlier steps.
- **Action results** are fields the action returns to its caller. Later steps can bind to them as **From a step → result**. Declare and publish an output separately when the same value should also be visible on a device.
- **Event payloads** are values attached to a trigger. Declare the event and its payload in the manifest, then call `context.emit(name, payload)`.

Use stable identifiers such as `read_uppercase` in `name` and human-readable text such as **Read uppercase** in `label`. Saved automations refer to identifiers.

## Pick field types and defaults

- `text` and `string` both accept Python strings and use the same regular input. Prefer `text` for new fields. Add `"multiline": true` to an option for a larger input. Use `text` with `"editor": "javascript"` for the special JavaScript editor.
- `boolean` accepts `true` or `false`. `integer` accepts whole numbers and `number` accepts finite integers or decimals. Set `min` or `max` for a numeric range.
- `object` accepts a JSON object and can declare nested `fields`. `array` accepts a JSON array and can declare an `items` schema. Use `json` for any JSON-compatible value.
- Use `secret` for a saved credential. It is omitted from public options and cannot declare a default. Keep credentials out of outputs, result fields, events, and logs.

Use `default` for a value the plugin can use when a field is omitted. Add `required` for fields that must be present. Action parameters are required by default when they have no default of their own. Use `nullable` to accept JSON `null`. The string `"17"` and the integer `17` are different input values.

For a fixed list, add an `options` array of `value` and `label` pairs to the field. For a dependent setting, add `show_if` with a sibling `field` and the value it must `equals`. For example, the following option is available when a separate `mode` option is set to `prefix`.

```json
{
  "name": "prefix",
  "label": "Prefix",
  "type": "text",
  "default": "",
  "show_if": { "field": "mode", "equals": "prefix" }
}
```

## Expose a second action

In the [message example](plugin-development.md#write-the-manifest), add this object to the device's `actions` array alongside `read`.

```json
{
  "name": "read_uppercase",
  "label": "Read uppercase",
  "parameters": [
    { "name": "prefix", "label": "Prefix", "type": "text", "default": "" }
  ],
  "result": [
    { "name": "message", "label": "Message", "type": "text", "required": true }
  ]
}
```

Replace the example's `plugin.py` with the following code.

```python
class Message:
    def __init__(self, options, context):
        self.options = options
        self.context = context

    def read_uppercase(self, prefix):
        return prefix + self.options["message"].upper()

    def invoke(self, name, parameters):
        if name == "read":
            message = self.options["message"]
        elif name == "read_uppercase":
            message = self.read_uppercase(parameters["prefix"])
        else:
            raise ValueError(f"Unknown action: {name}")

        result = {"message": message}
        self.context.publish(result)
        return result


def open_device(kind, options, context):
    return Message(options, context)
```

Choose **Read uppercase** in the test panel. Enter `{"message": "hello"}` in **Device options (JSON)** and `{"prefix": "Preview: "}` in **Action parameters (JSON)**. The result and published state should both contain `{"message": "Preview: HELLO"}`. Use the same typed result in an automation by binding the action's `message` field into a later step.

## Add an action based on a setting

Use the module-level `resolve(kind, options)` hook when the available capabilities depend on the saved options. Return the complete action list for that configuration if you override `actions`. Return an empty object to use the manifest as declared. Keep this hook independent of driver access and other live device I/O.

For a variant of the message example, keep only `read` in the manifest's `actions` array and add this device option.

```json
{
  "name": "enable_uppercase",
  "label": "Enable uppercase action",
  "type": "boolean",
  "default": false
}
```

Keep the previous `Message` implementation, including its `read_uppercase` branch, and add this function at the top level of `plugin.py`.

```python
def resolve(kind, options):
    if not options["enable_uppercase"]:
        return {}

    result_fields = [{"name": "message", "type": "text", "required": True}]
    return {
        "actions": [
            {"name": "read", "label": "Read message", "result": result_fields},
            {
                "name": "read_uppercase",
                "label": "Read uppercase",
                "parameters": [
                    {"name": "prefix", "label": "Prefix", "type": "text", "default": ""}
                ],
                "result": result_fields,
            },
        ]
    }
```

The draft action dropdown lists actions from the manifest. To try the generated action, enter `{"enable_uppercase": true, "message": "hello"}` in **Device options (JSON)**. Select **Custom action**, enter `read_uppercase` in **Action name**, and click **Run mock test** with `{}` as the parameters. The result is `{"message": "HELLO"}`. If the option is false, PinPilot reports an unknown action because the resolved device provides only `read`.

## Trigger a workflow from the plugin

Declare a custom event in the device's `events` array. Use the same event name and field keys when calling `context.emit("message_ready", {"message": message})`.

```json
{
  "name": "message_ready",
  "label": "Message ready",
  "payload": [{ "name": "message", "type": "text", "required": true }]
}
```

For example, call `emit()` inside the message action after forming its result. After installation, choose **Message ready** as an automation trigger and bind `message` from its trigger output. Draft tests display emitted events in **Test output**. Run the installed device to exercise actual workflow dispatch.

PinPilot also provides two generated events. With declared outputs, `value_changed` fires when a snapshot changes after the initial snapshot. With a declared action result, `completed_<action>` fires after a successful live action, even when two results match. Use a completion event to react to each action run. A result field with `"workflow_only": true` remains in the step result and is omitted from the completion event.

## Build an OS Info source

Create a **New data source** draft and replace its two files with these examples. The source publishes the operating system, kernel, architecture, and hostname of the PinPilot server. It uses Python's standard library.

Save this as `plugin.json`.

```json
{
  "protocol": 2,
  "plugin_id": "os-info",
  "name": "OS Info",
  "version": "1.0.0",
  "entry": "plugin.py",
  "devices": [{
    "kind": "os_info",
    "name": "OS Info",
    "category": "source",
    "outputs": [
      { "name": "os", "label": "Operating system", "type": "text" },
      { "name": "kernel", "label": "Kernel version", "type": "text" },
      { "name": "architecture", "label": "CPU architecture", "type": "text" },
      { "name": "hostname", "label": "Hostname", "type": "text" }
    ],
    "actions": [{
      "name": "read",
      "label": "Read OS info",
      "result": [
        { "name": "os", "type": "text", "required": true },
        { "name": "kernel", "type": "text", "required": true },
        { "name": "architecture", "type": "text", "required": true },
        { "name": "hostname", "type": "text", "required": true }
      ]
    }]
  }]
}
```

Save this as `plugin.py`.

```python
import platform


class OSInfo:
    def __init__(self, context):
        self.context = context

    def read(self):
        try:
            release = platform.freedesktop_os_release()
        except OSError:
            release = {}

        result = {
            "os": release.get("PRETTY_NAME") or platform.system(),
            "kernel": platform.release(),
            "architecture": platform.machine(),
            "hostname": platform.node(),
        }
        self.context.publish(result)
        return result

    def invoke(self, name, parameters):
        if name != "read":
            raise ValueError(f"Unknown action: {name}")
        return self.read()


def open_device(kind, options, context):
    device = OSInfo(context)
    device.read()
    return device
```

Run **Open device** to inspect the initial published state. Run **Read OS info** to inspect the action result. The mock test reads the server's actual OS information because the code reads system metadata. After installing, add **OS Info** as a data source to see its live values. Use the action in Automations to pass a hostname or OS field to another step.
