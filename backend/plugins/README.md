# PinPilot device plugins

Each built-in plugin has its own folder under `hardware/` or `data_sources/`. PinPilot runs shipped `plugin.py` declarations through the bundled v2 adapter. Built-in folders with `plugin.json` use the v2 package format directly. Shared GPIO Zero helpers live in `gpiozero_factory.py`.

Install third-party `.pinpilot.zip` packages from **Plugins**. See the [v2 author guide](../../docs/plugin-protocol-v2.md) and [example package](../../docs/examples/plugin-v2/) for package declarations, worker hooks, and configuration.

Packages live under `packages/` in the user plugin directory. Set `PINPILOT_PLUGIN_DIR` to change this directory. It defaults to `plugins/` beside the SQLite database.

For built-in Python declarations, use `FieldType` for option and output types, `PinRole` for GPIO roles, and the helpers in `base.py` for options, outputs, actions, and events. Keep each plugin ID and device kind unique. A device's declared actions, events, and outputs can be used in Automations. The plugin runtime implements the hardware behavior.
