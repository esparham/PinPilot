# Plugin development

Build an installable v2 package that returns a configurable message, then use its result in a workflow. You need a PinPilot checkout with Python dependencies installed, the `zip` command, and a running PinPilot workspace. Mock GPIO is enough for the entire example.

## Write the manifest

Create a directory outside the checkout for the files. Save the following as `plugin.json`. The plugin ID identifies the package across upgrades. The device kind identifies the source used by saved configurations and workflows. Choose your own unique identifiers when you publish a package.

```json
{
  "protocol": 2,
  "plugin_id": "example-message",
  "name": "Example message",
  "version": "1.0.0",
  "entry": "plugin.py",
  "devices": [{
    "kind": "example_message",
    "name": "Message",
    "category": "source",
    "options": [{ "name": "message", "label": "Message", "type": "text", "default": "Hello" }],
    "outputs": [{ "name": "message", "type": "text" }],
    "actions": [{
      "name": "read",
      "label": "Read message",
      "result": [{ "name": "message", "type": "text", "required": true }]
    }]
  }]
}
```

The `message` option supplies the saved text. The output declares a live port with the same name. The `read` action also declares a typed result for later workflow steps.

## Write the Python entry point

Save this as `plugin.py` next to the manifest. PinPilot opens a worker instance with the saved options and a context. The action publishes the message to the live port and returns it as its result.

```python
class Message:
    def __init__(self, options, context):
        self.options = options
        self.context = context

    def invoke(self, name, parameters):
        result = {"message": self.options["message"]}
        self.context.publish(result)
        return result


def open_device(kind, options, context):
    return Message(options, context)
```

## Package and validate

From the directory containing the two files, run the following. Both files need to be at the archive root.

```sh
zip /tmp/example-message.pinpilot.zip plugin.json plugin.py
```

Then run validation from the PinPilot repository root. Add `--check-runtime` to also import the entry point in a temporary environment and install any optional Python requirements.

```sh
.venv/bin/python -m backend.plugins.validate_package /tmp/example-message.pinpilot.zip --check-runtime
```

The command should report a valid package. If it reports a missing manifest or entry point, check the paths with `unzip -l /tmp/example-message.pinpilot.zip`. Fix descriptor or import errors before uploading.

## Install and use the plugin

1. Open **Plugins**, choose the ZIP under **Install a plugin file**, and select **Install plugin**. Open **Example message** to inspect its declared output and action.
2. Open **Data sources → Add a data source**, choose **Message**, name it `Demo message`, and enter `Hello from PinPilot` for the **Message** option. Select **Create source**.
3. In **Automations**, create a workflow with a **Manual** trigger. Use **+** to add **Demo message → Read message**. Select **Run step**, and check that the step result has a `message` field. The draft test shows the action result.
4. Add **Show result** after the message step. Set **Output to show** to **From a step → Read message → result → message**. Test the draft, publish it, and select **Run now**.
5. In **Run history**, open the run and confirm the last step shows `Hello from PinPilot`. The live action also publishes the message on the source.

![Published manual workflow with a Read message step feeding Show result](../../../public/help-images/plugin-development.png)

*The example plugin's action provides a typed result to the next step.*

![Run history with the Show result step expanded to display Hello from PinPilot](../../../public/help-images/plugin-run.png)

*The published run confirms the message passed through the binding.*

## Extend the device contract

- Add typed options and results with labels, defaults, required fields, and validation rules. Use the `secret` type for a saved secret so it is omitted from public configuration. Keep secrets out of events, results, errors, and logs.
- Use `resolve(kind, options)` to return configuration-dependent outputs, actions, events, resources, or a poll interval. Keep resolution independent of live device I/O. Use optional `preview(kind, options)` when the user needs to sample a draft. A preview can perform real I/O.
- Use `poll()` or `context.publish(values)` to update live state. Emit declared events with `context.emit(name, payload)`. PinPilot emits `value_changed` after the initial state when later snapshots change. A successful action with a declared result also emits `completed_<action>`.
- To support history per reading, declare `"history_mode": "published"` on the output and call `context.publish_reading(values)` for the outputs that actually produced a reading. Use `publish()` for current state. Draft action publications are discarded.
- For hardware, use the hardware category, declare selected GPIO pins with `pin_roles`, and claim additional resources with `resources` or `resolve()`. Declare bus addresses or chip selects for shared buses. Use `context.mock` for a test implementation with no peripheral I/O. Release handles and stop background work in `close()`.

## Add dependencies and panels

Put optional Python dependencies in a root-level `requirements.txt`. PinPilot installs dependencies in a package-specific virtual environment. OS drivers and device permissions must be available on the host. A worker runs as the PinPilot service user, so install only trusted code.

For custom UI, put files under `web/` and declare the setup or live panel path in the device manifest. Panels run in sandboxed iframes. Follow the v2 message contract for setup drafts, previews, live state, actions, and errors. Accept messages only from the parent and keep bodies JSON-compatible. PinPilot checks the frame and scopes requests to its device. Use generated fields and controls for the example above.

The [v2 protocol reference](https://github.com/esparham/PinPilot/blob/main/docs/plugin-protocol-v2.md) lists the descriptor fields, resource claim shapes, panel messages, and worker limits. A worker call has a 15-second response limit. Use short operations and consider concurrent calls to different device instances.

## Upgrade and troubleshoot

Keep `plugin_id`, device kinds, and existing action, event, and output identifiers stable. Lift the package version and validate it with compatible saved options before replacing it. An upgrade that removes an in-use kind or cannot reopen its device is rejected. Test an upgrade in mock mode with existing device instances and workflow bindings.

If the add-source picker has no **Message** entry, check **Plugins** for validation errors and confirm the package installed with category `source`. If an action fails, check **Run history** and [Diagnostics](diagnostics.md#read-backend-logs). Look for a missing import, a misnamed or missing result field, invalid options, or host permission errors. Use a named mock workspace to reproduce such problems without interacting with actual peripherals.

## Contribute a built-in plugin

Shipped plugins live under `backend/plugins/hardware/` or `backend/plugins/data_sources/`. A folder with `plugin.json` uses the v2 package format directly, as in the source example above. For a hardware contribution, read the [GPIO reference plugin](https://github.com/esparham/PinPilot/tree/main/backend/plugins/hardware/gpio_reference). Trace how its manifest declares GPIO and how its Python entry point opens a device and implements those actions and events. Use the [built-in plugin guide](https://github.com/esparham/PinPilot/blob/main/backend/plugins/README.md) for existing Python declarations that PinPilot exposes through the bundled v2 adapter.

Develop your contribution in a corresponding plugin folder. Start PinPilot in mock mode and check that the plugin appears in the catalog, the expected page offers its device type, and its actions, results, and events work in a draft and published workflow. Run the [repository test recipe](https://github.com/esparham/PinPilot#run-tests-and-build) with disposable state. For hardware changes, verify the real resource, driver, and electrical behavior on a Pi before claiming hardware support.
