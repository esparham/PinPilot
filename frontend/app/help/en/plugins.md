# Plugins

A plugin defines a device type, its settings, and what it can do. PinPilot ships hardware and data source plugins. Install optional packages from the [official PinPilot-Plugins repository](https://github.com/esparham/PinPilot-Plugins) through **Marketplace**, or upload a trusted v2 package.

![Installed plugins with category and source filters and the plugin file upload form](../../../public/help-images/plugins.png)

## Find plugins

Use the search field and filters above the list. **Installed** filters by category and source. **Marketplace** filters by category and status. **Updates** filters by category and source. Use **Previous** and **Next** below the list when there are more than 12 matches. Changing the search or a filter returns to the first page.

## Install from Marketplace

1. Open **Plugins → Marketplace** and find a package. Choose **Available to install** to see packages you can install.
2. Select **Install** on a package and confirm. A plugin runs as the PinPilot service user and can use resources that account can access. Installing may download Python dependencies.
3. Check **Installed**, then add a device of the new type on [Hardware](hardware.md) or [Data sources](sources.md).

Use **Updates** to check for newer versions, including compatible updates published independently for bundled plugins. Disconnect devices that use a plugin before updating it. Use **Refresh** to reload the signed official catalog. PinPilot checks the archive against the catalog before installation.

When a Marketplace listing declares a PinPilot version requirement, it displays **Requires PinPilot** followed by the supported versions. If your PinPilot version falls outside that range, the plugin is marked **Incompatible**.

## Repair a bundled plugin

In **Marketplace**, choose **Bundled** from the status filter and select **Repair**. The repair uses the copy included with your PinPilot installation, works offline, and keeps saved device settings and workflow bindings. It also restores that bundled version after an independent update. If you are repairing an interface, disconnect attached devices first.

**Repair** is available for installations that include a recovery copy.

## Inspect a plugin

Open **Plugins**. Choose a card to inspect the device category, configuration and pin roles, outputs, actions, and events it declares. Configuration can change the capabilities some plugins provide. Create the corresponding device on [Hardware](hardware.md) or [Data sources](sources.md).

## Install or replace a package

1. Obtain a trusted `.pinpilot.zip` package. A plugin runs as the PinPilot service user and can use resources that account can access.
2. Open **Installed**. Under **Install a plugin file**, choose the archive and select **Install plugin**. The plugin should appear in the catalog.
3. Add a device of the new type. Verify its live values or actions before using it in a workflow.
4. To update an installed package, upload the replacement with the same plugin ID. PinPilot validates the candidate and checks saved device configurations. If opening an instance fails during replacement, PinPilot restores the previous package's instances.

If the package requires a different PinPilot version, the install error shows the requirement and the version running on your instance. A rejected update keeps the previous plugin active. If a PinPilot version change makes an installed plugin incompatible, the package errors on **Installed** explain why it could not load. PinPilot keeps the package and its saved device settings.

Follow [Plugin development](plugin-development.md) to build, test, and package a plugin with the VS Code extension. When an install fails, check the package errors on this page and [Backend logs](diagnostics.md#read-backend-logs). A missing host driver or permission may need to be fixed outside the app.

## Upgrading from earlier v2 packages

If an optional plugin used by saved devices moved out of the app bundle, install the matching package from **Marketplace** and restart PinPilot to reload those devices. The old single-channel MCP3008 and standalone DC motor device kinds require manual reconfiguration. Use an MCP3008 interface with **Analog input**, or an L293D interface with its **DC motor** device, and review the related workflow bindings.

For a custom package, open its archived source with **Import ZIP** in the PinPilot extension for VS Code. Change the instance hook from `invoke` to `run` and move periodic reads into a Schedule workflow. Keep the existing package ID and device kinds when installing the updated package so existing devices can reopen.

## Edit a copy

Use **Copy or recover plugin** in the PinPilot extension for VS Code. A [copy](plugin-development.md#edit-an-installed-plugin-as-a-copy) has its own plugin ID and device kinds so you can install it as a separate plugin.

## Uninstall a package

Find devices using the package and review automations and recordings that depend on them. Remove the device instances, open the package's details, then choose **Uninstall plugin** and confirm. If the app refuses, check for remaining instances. Built-in plugins are shipped with PinPilot.
