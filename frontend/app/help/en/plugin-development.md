# Plugin development

Use the PinPilot extension for VS Code or code-server to develop v2 Python packages. A package can define devices, hardware interfaces, or data sources. This chapter builds a source with one action and passes its result to a workflow.

- [Plugin fields, actions, and events](plugin-capabilities.md) covers typed fields and configuration-dependent actions.
- [Plugin hardware, readings, and panels](plugin-runtime.md) covers resource claims, readings, worker hooks, and custom panels.
- [Plugin declaration reference](plugin-reference.md) lists pin roles, field types, and device categories.

## Develop in VS Code

1. Install the PinPilot VSIX and open **PinPilot** in the Activity Bar. For Remote SSH, install it in the remote workspace. See the [extension build and installation instructions](https://github.com/esparham/PinPilot/tree/main/vscode-extension).
2. Enter the PinPilot URL and administrator credentials, then select **Connect**. Requests run from the VS Code workspace host. Enter a URL that host can reach, such as the Pi's LAN address from a local VS Code window.
3. Choose the **Plugin type** and **UI authoring** mode, then select **New plugin**. Choose **Data source** and **App generated** for the example below. The wizard asks for a package name, ID, version, optional PinPilot version requirement, and author details. Choose a directory when prompted. With a PinPilot app checkout open, the extension creates the package under `backend/plugins/`.
4. Edit `plugin.json` and `plugin.py` in VS Code. Put additional modules and files in the package folder. Translate display strings in `locales/en.json` and add other locale files with the same keys.
5. The **Live preview** tab renders the selected kind and panel. Use **Preview settings** for input options or to try other languages and themes. Use **Components** for shared Vue controls and **Hardware** to inspect and test hardware.

The VS Code connection form accepts a username and password. If your main instance requires two-factor sign-in, connect the extension to a disposable development instance.

Use **Open plugin** for an existing folder or **Import ZIP** to unpack an archive. You can also create the files below manually, then open their folder in the extension.

## Edit an installed plugin as a copy

1. Connect the extension to the host and select **Copy or recover plugin**. Choose the package, then select a local destination.
2. A normal copy has its own plugin ID and device kinds. Its devices use `runtime_kind` to preserve the identifiers used by the original Python hooks. Check code outside those hooks for any hard-coded IDs. If you choose a package marked **Failed to load**, the editor opens a recovery draft with the original ID so you can repair it.
3. Validate and test the draft. Use **Build and install** to make it available in PinPilot, or **Export ZIP** to share it. A copied plugin can be configured as a separate device.

If the plugin bundles a Pico extension, the copy gets its own capability names. The driver and MicroPython source can keep using their original names. When attaching a device from the copy to a Pico, use **Install Pico extension** in [Hardware](hardware.md#install-a-pico-extension) when prompted.

## Test a draft

1. Select the device kind under **Live preview → Preview settings** and enter its **Options JSON**. Use `{}` to take defaults.
2. For an action, enter its parameter JSON under **Hardware** in the preview panel. Select **Run mock test** in the PinPilot sidebar.
3. Choose `open` to check initialization, or select a manifest action such as `read` to invoke it. A hardware interface also offers `exchange`. The next prompt takes comma-separated BCM pins. Leave it empty for a data source.
4. Inspect the result, published state, events, and logs in the test output. Use **Resolve dynamic definition** to check which actions a configuration exposes. To exercise a generated action that the test picker does not list, install the package on a disposable host and use the saved device's action.

Each test opens a fresh instance with mock GPIO. Draft Python runs with the PinPilot service account's access and can still use files and network APIs. The test worker uses the service's Python dependencies. Package installation uses `requirements.txt` to populate a separate virtual environment.

## Run plugin behavior tests

In the plugin source repository, install the test dependencies from `requirements-test.txt` and run `python -m tests` from the repository root. In a multi-plugin checkout such as PinPilot-Plugins, run `python -m tests <package-folder-name>` to test one package.

In a trusted VS Code workspace, select the package and choose **Run plugin tests** in the PinPilot development view or **PinPilot: Run Plugin Tests** from the Command Palette. The extension runs the same tests and shows the results in **PinPilot Plugin Tests** in Output. A repository-local `.venv` lets the terminal and extension use the same Python environment.

The [plugin starter](https://github.com/esparham/PinPilot/tree/main/docs/examples/plugin-starter) includes the test runner and a GitHub Actions example. Official add-on releases require passing behavior tests and runtime validation of the release ZIPs.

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

Save this as `plugin.py` alongside the manifest. PinPilot opens a worker instance with the saved options and a context. The action publishes the message to the live port and returns it as its result.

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

In VS Code, use **Validate**, **Run mock test**, and **Export ZIP** in that order. To build the same example from a checkout, put both files at the archive root and run the following from the directory containing them.

```sh
zip /tmp/example-message.pinpilot.zip plugin.json plugin.py
```

Then run validation from the PinPilot repository root. Add `--check-runtime` to also import the entry point in a temporary environment and install any optional Python requirements.

```sh
.venv/bin/python -m backend.plugins.validate_package /tmp/example-message.pinpilot.zip --check-runtime
```

The command should report a valid package. If it reports a missing manifest or entry point, check the paths with `unzip -l /tmp/example-message.pinpilot.zip`. The manifest's `entry` path must match the Python file in the archive, including any subdirectory.

## Install and use the plugin

1. Select **Build and install** in VS Code, or upload the ZIP under **Plugins → Installed → Install a plugin file**. Open **Example message** in the catalog to inspect its declared output and action.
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

Built-in packages live under `backend/plugins/hardware/`, `backend/plugins/hardware_interfaces/`, or `backend/plugins/data_sources/`. The GPIO reference package lives under `docs/examples/gpio_reference/` in the PinPilot repository. Optional official packages live in the [PinPilot-Plugins repository](https://github.com/esparham/PinPilot-Plugins). Every shipped plugin uses the v2 package format in the example above. For a hardware contribution, read the [GPIO reference plugin](https://github.com/esparham/PinPilot/tree/main/docs/examples/gpio_reference). Trace how its manifest declares GPIO and how its Python entry point opens a device and implements those actions and events. Use the [built-in plugin guide](https://github.com/esparham/PinPilot/blob/main/backend/plugins/README.md) for package layout and shared driver helpers.

Develop your contribution in a corresponding plugin folder. Start PinPilot in mock mode and check that the plugin appears in the catalog, the expected page offers its device type, and its actions, results, and events work in a draft and published workflow. Run the [repository test recipe](https://github.com/esparham/PinPilot/blob/main/docs/DEVELOPMENT.md#run-tests-and-build) with disposable state. For hardware changes, verify the real resource, driver, and electrical behavior on a Pi before claiming hardware support.
