# Plugins

A plugin defines a device type, its settings, and what it can do. PinPilot ships hardware and data source plugins and accepts third-party Python packages in the v2 format.

![Marketplace showing official hardware, hardware interface, and data source packages](../../../public/help-images/plugins.png)

## Install from Marketplace

1. Open **Plugins → Marketplace**. Search by name or filter by **Hardware**, **Hardware interfaces**, or **Data sources**.
2. Select **Install** on a package and confirm. A plugin runs as the PinPilot service user and can use resources that account can access. Installing may download Python dependencies.
3. Check **Installed**, then add a device of the new type on [Hardware](hardware.md) or [Data sources](sources.md).

Use **Updates** to check for newer versions. Disconnect devices that use a plugin before updating it. Use **Refresh** to reload the official catalog.

When a Marketplace listing declares a PinPilot version requirement, it displays **Requires PinPilot** followed by the supported versions. If your PinPilot version falls outside that range, the plugin is marked **Incompatible**.

## Inspect a plugin

Open **Plugins**. Choose a card to inspect the device category, configuration and pin roles, outputs, actions, and events it declares. Configuration can change the capabilities some plugins provide. Create the corresponding device on [Hardware](hardware.md) or [Data sources](sources.md).

## Install or replace a package

1. Obtain a trusted `.pinpilot.zip` package. A plugin runs as the PinPilot service user and can use resources that account can access.
2. Open **Installed**. Under **Install a plugin file**, choose the archive and select **Install plugin**. The plugin should appear in the catalog.
3. Add a device of the new type. Verify its live values or actions before using it in a workflow.
4. To update an installed package, upload the replacement with the same plugin ID. PinPilot validates the candidate and checks saved device configurations. If opening an instance fails during replacement, PinPilot restores the previous package's instances.

If the package requires a different PinPilot version, the install error shows the requirement and the version running on your instance. A rejected update keeps the previous plugin active. If a PinPilot version change makes an installed plugin incompatible, the package errors on **Installed** explain why it could not load. PinPilot keeps the package and its saved device settings.

Open **Develop plugins** to build your own data source or hardware integration. Follow [Plugin development](plugin-development.md) to test and package it in PinPilot. When an install fails, check the package errors on this page and [Backend logs](diagnostics.md#read-backend-logs). A missing host driver or permission may need to be fixed outside the app.

## Upgrading from earlier v2 packages

For a custom package, open its archived source with **Import package as draft** in Plugin Development. Change the instance hook from `invoke` to `run` and move periodic reads into a Schedule workflow. Keep the existing package ID and device kinds when installing the updated package so existing devices can reopen.

## Edit a copy

Open an installed v2 package's details and choose **Edit a copy**. This opens a new draft in [Develop plugins](plugin-development.md#edit-an-installed-plugin-as-a-copy) with its own plugin ID and device kinds. Install the draft to make the copy available as a separate plugin.

## Uninstall a package

Find devices using the package and review automations and recordings that depend on them. Remove the device instances, open the package's details, then choose **Uninstall plugin** and confirm. If the app refuses, check for remaining instances. Built-in plugins are shipped with PinPilot.
