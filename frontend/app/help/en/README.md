# PinPilot Help

Use the **Help** link in PinPilot to browse and search these chapters in the app. The guide is available in English. Start with the mock GPIO tutorial, then use the workspace chapters or follow the plugin authoring guides for VS Code.

- [Getting started](getting-started.md)
- [Overview](overview.md)
- [Hardware](hardware.md)
- [Data sources](sources.md)
- [Output history](history.md)
- [Automations](automations.md)
- [State machines](state-machines.md)
- [Plugins](plugins.md)
- [Settings](settings.md)
- [Diagnostics](diagnostics.md)
- [Command-line tools](cli.md)
- [Plugin development](plugin-development.md)
  - [Plugin fields, actions, and events](plugin-capabilities.md)
  - [Plugin hardware, readings, and panels](plugin-runtime.md)
  - [Plugin declaration reference](plugin-reference.md)

## Maintain the guide

Review these chapters when a change is ready to commit. Update the affected steps and examples to match the final screens, commands, and plugin contracts. Keep chapter filenames and existing heading anchors stable where possible. Capture replacement screenshots in the English UI with disposable mock data and put them in `frontend/public/help-images/`. Include the Help updates in the same commit as the change.
