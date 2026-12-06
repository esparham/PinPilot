# Settings

Settings groups browser preferences, the host board, account details, credentials, project transfer, and version information.

![Settings open to Appearance with theme, accent, and language controls](../../../public/help-images/settings.png)

*Appearance preferences apply to the current browser.*

## Appearance and board profile

Open **Appearance** to change the theme, accent, UI size, density, motion, contrast, or language. The browser remembers the choices. Help articles are currently written in English.

Open **Board profile** to see the selected Raspberry Pi model, header size, and GPIO access mode. If the detected model is wrong or you are working in mock mode, select the intended profile. PinPilot requires existing configured devices to be removed before changing the board profile. Review your device assignments and export the project first if you need to move the configuration.

## Account

The **Account** tab shows the administrator account and provides **Sign out**. On a service installation, reset a forgotten password on the host.

```sh
sudo pinpilot admin list
sudo pinpilot admin reset-password
```

For a development checkout, use `.venv/bin/python -m backend.cli admin reset-password` with the same environment and database as the backend. On an installation with a non-default database, pass the path using `sudo pinpilot --db /absolute/path/to/pinpilot.db admin reset-password`. Resetting revokes saved sessions. If an already-connected dashboard needs to close immediately, restart the service.

## Credentials

Open **Credentials**, create a named credential for the intended service, and fill in the fields for its type. In a source or workflow input that supports it, select the saved credential instead of copying the value into code. If an action cannot authenticate, confirm the credential type, saved value, and service URL. Update a rotated credential and retest its dependent workflows.

## Project transfer

1. Use **Export project** to download device and workflow configuration. Review the file before sharing it because inline scripts and free-form text can contain sensitive values.
2. On the destination, choose the export file and preview the import. Resolve device, name, or pin conflicts and choose the desired mappings.
3. Import the project and re-enter or remap credentials as needed. Published workflows arrive paused. Verify the target hardware and test drafts before starting those workflows.

Project transfer handles configuration. Keep a separate host-level backup if you also need runtime state such as history or installed packages.

## About PinPilot

Open **About PinPilot** to check the installed version, license, and repository link when available. Include the version and relevant redacted logs when reporting a problem.
