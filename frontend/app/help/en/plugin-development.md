# Plugin development

Use **Plugins → Develop plugins** to build an installable v2 Python package in PinPilot. A package can define one or more device types. Use the data source template for software integrations such as system information, files, or web APIs. Use the GPIO template for sensors, inputs, and outputs wired to a board.

- Follow this chapter to edit, test, install, and use your first plugin in an automation.
- See [Plugin fields, actions, and events](plugin-capabilities.md) for field types, multiple actions, **Custom action**, and a complete OS Info plugin.
- See [Plugin hardware, readings, and panels](plugin-runtime.md) for GPIO and bus claims, periodic readings, setup previews, and custom panels.
- Look up predefined pin roles, interfaces, field types, and options in the [Plugin declaration reference](plugin-reference.md).

## Develop in PinPilot

1. Select **New data source** or **New GPIO plugin** to create a draft. Use the **Draft** selector to switch between packages. Drafts are stored in the current browser for your account. Use **Download ZIP** to keep a copy outside the browser.
2. With `plugin.json` selected, set the package name and, optionally, enter an author name, an HTTPS author page such as a GitHub profile, and an HTTPS project repository. The exported package carries these values and Plugin Details displays them.
3. Use **+** on the file tabs to add a helper such as `helpers.py`. Import it from `plugin.py` using `from helpers import your_function`. Renaming the entry file from its tab updates `entry` in `plugin.json`. If you rename a helper, update its imports in your code. The editor highlights syntax and matching brackets and offers suggestions for manifest field types and Python calls such as `context.emit(`.
4. Select **Validate** to check Python syntax and the manifest. Use **Test draft** to exercise the code.
5. Use **Download ZIP** to keep or share the package, or select **Install plugin** to install it on this instance. After installation, add a device and use its action in Automations.

## Develop in VS Code

Open the **PinPilot** sidebar and connect to your PinPilot instance. In the **New plugin** wizard, you can enter a host version requirement such as `>=0.2.0,<1.0`. The extension writes it to `requires_pinpilot` in the manifest.

Select **Copy or recover plugin** to copy an installed plugin under a new ID or open a recoverable package that failed to load. Recovered packages keep their original ID so you can correct the problem and reinstall them.

For a bundled Marketplace update, keep the original plugin ID and device kinds and set `bundled_update` to `true` with an explicit `requires_pinpilot` constraint. Use **Export ZIP** to build the package. PinPilot installs bundled updates through **Plugins → Marketplace**.

## Edit an installed plugin as a copy

1. In **Plugins**, open the original package and select **Edit a copy**. You can copy any shipped package. Use **Import package as draft** to edit the files from a ZIP, including a package written for the earlier v2 contract.
2. Edit the new draft's files. PinPilot gives the copy a separate plugin ID, display name, and device kinds. A copied device's `runtime_kind` keeps the kind string that its Python hooks expect. Check any hard-coded plugin IDs or device kinds that the code uses outside those hooks.
3. Use **Validate** and **Run mock test**, then select **Install plugin**. Choose the copy by name when adding a device. Your existing devices and automations continue to use the original.

The copy contains the package's source and assets. Binary assets are carried through to the exported ZIP. Device settings, recordings, and dependency environments belong to the installed instance. The editor supports up to 128 files and a 1 MB draft request.

## Test a draft

1. Select the **Component type** to test. For a hardware device, enter the BCM pin numbers in the order specified by `pin_roles`. Enter test settings as a JSON object in **Device options (JSON)**. Use `{}` to rely on the manifest defaults.
2. Pick an **Operation**. **Open device** tests setup and any state published by `open_device()`. **Run action** calls one action on the new instance.
3. For an action, select **Resolve actions**, then choose the action and enter its inputs in **Action parameters (JSON)**. To test a workflow binding, enter a sample such as `{"result":{"enabled":false}}` in **Predecessor output (optional JSON)** and use `{"enabled":{"$ref":{"step":"previous","path":["result","enabled"]}}}` as the parameters. For the GPIO template, use BCM pin 17 and select **Set output**. Enter `{"enabled": false}` to override the default action input.
4. Select **Run mock test**. Inspect the resolved inputs, result, published state, events, and logs. If a Python traceback includes a draft file, select its file and line to jump to the error. To capture a diagnostic from your plugin, use `print()` and keep secrets out of the message.

Each run opens a fresh device, so state from the previous test is discarded. Draft tests use a mock GPIO Zero pin factory while live devices and automations keep running, even on a server in hardware mode. Other drivers can use `context.mock` to choose simulated I/O. Drafts run as trusted Python with the PinPilot service account's access. A draft can still read host files or make network requests if its code does so.

The test worker uses the Python dependencies available to the PinPilot service. Installation uses the package's `requirements.txt` to install dependencies into its own virtual environment. Validate imports and hardware behavior separately if a plugin needs a package or driver unavailable to the test worker.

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

If your plugin depends on a specific PinPilot version, add an optional top-level `requires_pinpilot` field. Use `"requires_pinpilot": "==0.2.0"` for an exact release or `"requires_pinpilot": ">=0.2.0,<1.0"` for a range. You can validate and download the draft even if your instance runs a different version. Running it locally or installing it requires a version that matches the constraint.

## Write the Python entry point

Paste this into the `plugin.py` tab or save it alongside the manifest. PinPilot opens a worker instance with the saved options and a context. The action publishes the message to the live port and returns it as its result.

```python
class Message:
    def __init__(self, options, context):
        self.options = options
        self.context = context

    def run(self, name, parameters):
        if name != "read":
            raise ValueError(f"Unknown action: {name}")
        result = {"message": self.options["message"]}
        self.context.publish(result)
        return result


def open_device(kind, options, context):
    return Message(options, context)
```

## Package and validate

In **Develop plugins**, use **Validate**, **Run mock test**, and **Download ZIP** in that order. To build the same example from a checkout, put both files at the archive root and run the following from the directory containing them.

```sh
zip /tmp/example-message.pinpilot.zip plugin.json plugin.py
```

Then run validation from the PinPilot repository root. Add `--check-runtime` to also import the entry point in a temporary environment and install any optional Python requirements.

```sh
.venv/bin/python -m backend.plugins.validate_package /tmp/example-message.pinpilot.zip --check-runtime
```

The command should report a valid package. If it reports a missing manifest or entry point, check the paths with `unzip -l /tmp/example-message.pinpilot.zip`. The manifest's `entry` path must match the Python file in the archive, including any subdirectory.

## Install and use the plugin

1. Select **Install plugin** in the editor, or upload the ZIP under **Plugins → Install a plugin file**. Open **Example message** in the catalog to inspect its declared output and action.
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
- Use `resolve(kind, options)` to return configuration-dependent outputs, actions, events, or resources. Keep resolution independent of live device I/O. Use optional `preview(kind, options)` when the user needs to sample a draft. A preview can perform real I/O.
- Use `context.publish(values)` to update live state. Emit declared events with `context.emit(name, payload)`. PinPilot emits `value_changed` after the initial state when later snapshots change. A successful action with a declared result also emits `completed_<action>`.
- To support history per reading, declare `"history_mode": "published"` on the output and call `context.publish_reading(values)` for the outputs that actually produced a reading. Use `publish()` for current state. Draft action publications are discarded.
- For hardware, use the hardware category, declare selected GPIO pins with `pin_roles`, and claim additional resources with `resources` or `resolve()`. Declare bus addresses or chip selects for shared buses. Use `context.mock` for a test implementation with no peripheral I/O. Release handles and stop background work in `close()`.

## Add dependencies and panels

Put optional Python dependencies in a root-level `requirements.txt`. PinPilot installs dependencies in a package-specific virtual environment. OS drivers and device permissions must be available on the host. A worker runs as the PinPilot service user, so install only trusted code.

For custom UI, put files under `web/` and declare the setup or live panel path in the device manifest. Panels run in sandboxed iframes. Follow the v2 message contract for setup drafts, previews, live state, actions, and errors. Accept messages only from the parent and keep bodies JSON-compatible. PinPilot checks the frame and scopes requests to its device. Use generated fields and controls for the example above.

See [Plugin hardware, readings, and panels](plugin-runtime.md) for resource claims, a panel exchange, and worker behavior. The protocol reference lists the full descriptor and wire format. [V2 protocol reference](https://github.com/esparham/PinPilot/blob/main/docs/plugin-protocol-v2.md)

## Upgrade and troubleshoot

Keep `plugin_id`, device kinds, and existing action, event, and output identifiers stable. Lift the package version and validate it with compatible saved options before replacing it. An upgrade that removes an in-use kind or cannot reopen its device is rejected. Test an upgrade in mock mode with existing device instances and workflow bindings.

- **The device type is missing after installation.** Check the package errors in **Plugins**. Confirm that the device has category `source` for Data sources or `hardware` for Hardware.
- **An action is missing or reports an unknown name.** Check its `name` in `plugin.json` and the branches in `run()`. For a generated action, use the test options that activate it and select **Resolve actions**.
- **The result is empty or validation fails.** Return a dictionary with the keys and types declared in `result`. To display the value on the live device, declare the corresponding output and publish it.
- **The test reports a missing import.** Confirm the helper is in the draft at the expected path. For a third-party library, check which environment has the dependency and include it in `requirements.txt` for installation.
- **An installed device fails after a mock test succeeds.** Check the driver, service account permissions, wiring, and pin or bus ownership. Use **Run history** for workflow errors and [Diagnostics](diagnostics.md#read-backend-logs) for service and worker logs.

## Contribute a built-in plugin

Built-in packages live under `backend/plugins/hardware/`, `backend/plugins/hardware_interfaces/`, or `backend/plugins/data_sources/`. The GPIO reference package lives under `docs/examples/gpio_reference/` in the PinPilot repository. Optional official packages live in the [PinPilot-Plugins repository](https://github.com/esparham/PinPilot-Plugins). Every shipped plugin uses the v2 package format in the example above. For a hardware contribution, read the [GPIO reference plugin](https://github.com/esparham/PinPilot/tree/main/backend/plugins/hardware/gpio_reference). Trace how its manifest declares GPIO and how its Python entry point opens a device and implements those actions and events. Use the [built-in plugin guide](https://github.com/esparham/PinPilot/blob/main/backend/plugins/README.md) for package layout and shared driver helpers.

Develop your contribution in a corresponding plugin folder. Start PinPilot in mock mode and check that the plugin appears in the catalog, the expected page offers its device type, and its actions, results, and events work in a draft and published workflow. Run the [repository test recipe](https://github.com/esparham/PinPilot#run-tests-and-build) with disposable state. For hardware changes, verify the real resource, driver, and electrical behavior on a Pi before claiming hardware support.
