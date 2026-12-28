# PinPilot Plugin Development

Install the VSIX in VS Code 1.90+ or code-server using **Extensions: Install from VSIX…**, then select **PinPilot** in the Activity Bar. See [Build the VSIX](#build-the-vsix) if you are working from source. For Remote SSH, install it in the remote workspace.

Connect with the URL and administrator credentials of your current PinPilot installation. Network requests run from the workspace extension host. Use your Pi's network address from a laptop, or its loopback address when the extension runs on the Pi. The connection URL, username, password, and session are restored between panel openings and VS Code restarts. Credentials are stored in VS Code SecretStorage. In development, connect to the Pi’s backend port (normally `http://pi.local:8000`) or the Nuxt port with its `/api` proxy configured (normally `http://pi.local:3000`). The backend must listen on an address reachable from the laptop. The connection section shows progress, success, and request errors beside the URL.

Use a disposable development instance if your regular PinPilot instance requires two-factor sign-in. The extension connection form takes a username and password.

Create a data source, hardware device, or hardware interface with generated UI, HTML, or Vue. The wizard asks for a display name, plugin ID, version, optional PinPilot host requirement, author, website, and repository URL. Website and repository links are optional HTTPS URLs. With a PinPilot repository open, new plugins go directly into `backend/plugins/data_sources`, `backend/plugins/hardware`, or `backend/plugins/hardware_interfaces`. Vue panels created in the repository reference their compiled assets under `/plugin-ui/v1/panels/<plugin-id>/`, served from `frontend/public` in development and the compiled frontend in production. Export and installation rewrite these links to the generated files included in the ZIP. Without a repository in the workspace, choose a destination folder. Edit the manifest and Python entry point using VS Code. Every starter includes `locales/en.json` with English display text for the device and its custom panel, if selected. Add other flat locale files using the same keys. Use **Open plugin**, **Import ZIP**, or **Copy or recover plugin** from the sidebar. For the [official plugins repository](https://github.com/esparham/PinPilot-Plugins), open a package folder under its `plugins/` directory, or choose that directory as the destination for a new package. If PinPilot reports a recoverable package that failed to load, the picker shows the error and lets you open its source as a local draft with the original plugin ID.

Creating or opening a plugin opens the PinPilot Preview editor panel beside your code. Its tabs contain the live preview, component library, and hardware bench. You can move the panel to another editor group. Use **PinPilot: Open Preview Panel** to reopen it. Live preview refreshes while editing workspace files. Pick a device kind and setup/live/source panel, supply options, and choose a language, theme, and accent. The language selector lists the plugin’s locale files and uses English as the fallback. Vue single-file components compile inside the extension using PinPilot's compiler. Its WebAssembly bytes are embedded in the webview bundle so Remote SSH requires no separate compiler download. The component library is bundled with the extension and lists the public SDK components, usage examples, and source contracts as soon as it opens.

Validate, export, and install use the connected backend's v2 validator and installer. Use a PEP 440 specifier such as `>=0.2.0,<1.0` for `requires_pinpilot`. You can validate and export drafts targeting another host version. Running or installing those drafts requires a matching host. To prepare a bundled update, retain its plugin ID and device kinds and set `bundled_update: true` and an explicit `requires_pinpilot` range in the manifest. Use Export ZIP to build the package. Bundled updates are distributed and installed through the PinPilot Marketplace. Export/install compile every declared Vue panel. The VSIX contains the UI SDK, styles, compiler, and WebAssembly asset, so production PinPilot needs no development server.

Use **Run mock test** to open a draft instance or invoke a manifest action on the connected host with simulated GPIO. A hardware interface also provides an `exchange` test option. Set options and parameters in the preview panel before running the test.

The hardware bench can invoke an explicitly selected active device's actions. It can also claim unused BCM pins, read inputs, toggle outputs, and pulse outputs for 250 ms. PinPilot checks board support and existing claims. Claims expire after 30 seconds without a heartbeat and close when the extension is disposed or the service stops.

## Run plugin behavior tests

Open the plugin **source repository** as a trusted VS Code workspace and select
its package folder in the PinPilot development view. Use **PinPilot: Run Plugin
Tests** from the Command Palette or **Run plugin tests** in the view. The
extension saves your changes, runs the test command in the workspace, and
streams results to **PinPilot Plugin Tests** in Output. For Remote SSH, install
the test environment on the remote host. The extension uses the repository's
`.venv` if present. Set `pinpilot.testPython` to use another Python executable.

Run `python -m tests` from the source repository root before pushing. In a
multi-plugin repository such as PinPilot-Plugins, run
`python -m tests <package-folder-name>` for the selected package's
`plugins/<category>/<package-folder-name>/tests/` suite. For bundled plugins,
add both PinPilot and PinPilot-Plugins to the same trusted workspace and select
the package under PinPilot's `backend/plugins/`. The extension runs the matching
`bundled/<category>/<package-folder-name>/tests/` suite from PinPilot-Plugins
against the selected PinPilot checkout. The [plugin starter](../docs/examples/plugin-starter/)
includes the runner, a mock action test, and a GitHub Actions example. Add
`test_*.py` files under `tests/` and put test dependencies in
`requirements-test.txt` at the repository root.

## Build the VSIX

Run from the PinPilot repository root with Node.js 22.22+.

```sh
npm --prefix frontend ci
npm --prefix frontend run build:plugin-ui
npm --prefix vscode-extension ci
npm --prefix vscode-extension run compile
npm --prefix vscode-extension run package -- --no-dependencies
```

See the [plugin development guide](../frontend/app/help/en/plugin-development.md) for a complete example and the [v2 protocol](../docs/plugin-protocol-v2.md) for manifest and panel contracts.
