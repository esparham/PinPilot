# PinPilot device plugins

Each built-in plugin has its own folder under `hardware/`, `hardware_interfaces/`, or `data_sources/`. Put built-in packages that provide endpoints for other devices under `hardware_interfaces/` and declare them with the `hardware` device category. See the [hardware interface author guide](../../docs/HARDWARE_INTERFACES.md) for the manifest and runtime contract.

Every shipped plugin has a `plugin.json` manifest and uses the same v2 package loader and worker as installed packages. Shared GPIO Zero helpers live in [runtime/gpiozero_factory.py](runtime/gpiozero_factory.py). Install bundled dependencies with `python backend/install_requirements.py` from the repository root.

Optional official plugins live in [PinPilot-Plugins](https://github.com/esparham/PinPilot-Plugins). Use **Plugins → Marketplace** to install them. Catalog schema 1 targets protocol 2 and SDK revision 1. `backend.plugins.sdk.gpio_hooks(__file__)` supplies resolve and open_device hooks for stock GPIO kinds with a single-device manifest. Shared drivers remain in the host. Include GPIO Zero and the platform driver dependencies in the plugin environment.

Install third-party `.pinpilot.zip` packages from **Plugins → Installed**. The [VS Code extension](../../vscode-extension/README.md) creates, tests, and exports v2 packages. See the [v2 author guide](../../docs/plugin-protocol-v2.md), [GPIO button and LED example](../../docs/examples/gpio_reference/), and [example package](../../docs/examples/plugin-v2/) for package declarations, worker hooks, and configuration. See [Vue panels and shared controls](../../docs/plugin-protocol-v2.md#vue-panels-and-shared-controls) for the browser SDK.

Packages live under `packages/` in the user plugin directory. Set `PINPILOT_PLUGIN_DIR` to change this directory. It defaults to `plugins/` beside the SQLite database.

Use the manifest for option and output types, GPIO roles, actions, and events. Implement `run(name, parameters)` on the instance for explicit runs. Keep each plugin ID and device kind unique. A device's declared actions, events, and outputs can be used in Automations. The plugin runtime implements the hardware behavior.
