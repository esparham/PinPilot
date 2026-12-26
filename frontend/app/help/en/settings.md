# Settings

Open **Settings** and choose a section from the sidebar or the **Settings section** dropdown on smaller screens. **This browser** contains appearance and workspace navigation preferences. **This PinPilot instance** contains board, workflow MQTT, account, credential, and project settings. **Support** contains version and license information.

![Settings open to Appearance with theme, accent, and language controls](../../../public/help-images/settings.png)

*Appearance preferences apply to the current browser.*

## Appearance and board profile

Open **Appearance** to choose a theme and accent under **Colors**. Under **Readability**, adjust the font family, interface size, layout density, motion, or contrast. Use **Language** to change the interface language. The browser remembers the choices. Help articles are currently written in English.

Open **Board profile** to see the active profile, detection status, header size, and GPIO access mode. If the detected model is wrong or you are working in mock mode, select the intended profile. The result appears next to the selector.

If GPIO assignments or other hardware resources block a profile change, choose **Open Hardware** to review the affected devices. Export the project first if you need to move the configuration, then remove the devices using those resources before trying again.

## Workflow MQTT

Open **Settings → Workflow MQTT** to configure the optional MQTT 5 connection for workflow triggers and actions. You can also open it from the **Workflow MQTT** status on Home. Pico hardware connections are configured in **Hardware**.

![Workflow MQTT settings showing a connected broker and a selected saved credential](../../../public/help-images/workflow-mqtt.png)

1. Turn on **Enable Workflow MQTT** and enter the **Broker host**. Turn on **Use TLS** if your broker requires it. Leave **Broker port** blank to use 1883 for TCP or 8883 for TLS.
2. If the broker requires authentication, enter the **Username**. Choose a **Saved credential for Password**, select **Add credential** to create one, or type the password directly.
3. Choose **Test connection** to check the settings, then choose **Save** to apply them. Review **Connection status** for the active connection.

Settings saved in the app take precedence over the host environment. Choose **Use host configuration** to clear the app settings and return to the host configuration. To disable workflow MQTT, turn off **Enable Workflow MQTT** and save.

After replacing the value of a saved credential, return to **Workflow MQTT** and save to reconnect using the updated value. See [Diagnostics](diagnostics.md#check-mqtt) for help with connection errors.

## Workspace navigation

Open **Workspace navigation** to choose your home page, show or hide sidebar counts, and choose which links appear in the sidebar. Use the up and down buttons to change their order. Choose **Reset navigation preferences** to restore the defaults.

## Account

The **Account** section shows the administrator account and provides **Sign out**. On a service installation, reset a forgotten password on the host.

```sh
sudo pinpilot admin list
sudo pinpilot admin reset-password
```

For a development checkout, use `.venv/bin/python -m backend.cli admin reset-password` with the same environment and database as the backend. On an installation with a non-default database, pass the path using `sudo pinpilot --db /absolute/path/to/pinpilot.db admin reset-password`. Resetting revokes saved sessions. The service closes live browser connections when it next checks their sessions. Resetting the password preserves enabled two-factor authentication; see below for lost-authenticator recovery.

## Credentials

Open **Credentials**, create a named credential for the intended service, and fill in the fields for its type. In a source or workflow input that supports it, select the saved credential instead of copying the value into code. If an action cannot authenticate, confirm the credential type, saved value, and service URL. Update a rotated credential and retest its dependent workflows.

## Project transfer

1. Open **Project import & export** and choose **Export project** to download device, workflow, and state machine configuration as JSON. Review the file before sharing it because inline scripts and free-form text can contain sensitive values.
2. On the destination, choose the export file and preview the import. Resolve device, name, or pin conflicts and choose the desired mappings.
3. Install any required plugins on the destination, then import the project and re-enter or remap credentials as needed. Published workflows and state machines arrive paused. Verify the target hardware and test drafts before starting them.

Project transfer handles configuration, including references between workflows and their [subworkflows](automations.md#reuse-a-workflow), and [state machines](state-machines.md). After importing, start published subworkflows before starting the workflows that call them. Configure [Workflow MQTT](#workflow-mqtt) on the destination if imported workflows use MQTT. Keep a separate host-level backup if you also need runtime state such as history or installed packages.

## About PinPilot

Open **About PinPilot** to see the running version or the commit for a source checkout, along with the license and repository link when available. **Latest published release** links to the most recent PinPilot release on GitHub, including prereleases. When the release lookup is unavailable, choose **GitHub releases** to open the releases page.

Include the running version or source commit and relevant redacted logs when reporting a problem.

## Two-factor authentication

In **Settings → Account**, choose **Set up authenticator** and enter your password. Scan the QR code in Google Authenticator, Microsoft Authenticator, Apple Passwords, or another TOTP app. You can also enter the **Manual setup key**. Enter the app's six-digit code and choose **Enable two-factor authentication**. Setup expires after 10 minutes; restart setup if it expires.

- **Google Authenticator:** add an account, then scan the QR code or enter the setup key.
- **Microsoft Authenticator:** add **Other account**, then scan the QR code.
- **Apple Passwords:** open the password entry for your PinPilot address, choose the option to set up a verification code, then scan the QR code or enter the setup key.

PinPilot uses SHA-1 TOTP with six digits and a 30-second interval, carried in a standard `otpauth://totp` QR code. No cloud account or email/SMS delivery is required. The Pi and phone must have accurate clocks. If a freshly generated code is rejected, check time synchronization and use the next unused code; a successfully used code cannot be reused, including the code used to finish enrollment.

After enabling, save the ten recovery codes using **Download recovery codes** or copy them from the screen, then choose **I saved these codes**. Each code works once instead of an authenticator code. They are shown only when created. Keep them somewhere safe, separate from the PinPilot server. The downloaded text file is sensitive.

Sign-in now asks for your password and then an **Authenticator or recovery code**. CLI service commands also prompt for the code. See [Command-line tools](cli.md) for scripting.

To replace recovery codes or disable 2FA, use the controls in **Settings → Account** and provide your password plus an unused authenticator or recovery code. Replacing codes invalidates all previous recovery codes. Enabling, disabling, and replacing recovery codes revoke other sessions and close their live browser connections. The current browser receives a new session.

If you lose the authenticator, sign in with a recovery code. To enroll a replacement authenticator, disable 2FA using an unused recovery code, then set it up again. If no recovery codes remain, recover locally on the server:

```sh
sudo pinpilot admin reset-2fa --yes
```

This removes the authenticator and recovery codes and revokes all sessions. It does not change the password. For a source checkout, use `.venv/bin/python -m backend.cli admin reset-2fa --yes` with the backend's environment and database. Add a username after `reset-2fa` if needed. Password reset preserves enabled 2FA; use the separate recovery command when the authenticator is lost.

Authenticator keys are encrypted using PinPilot's server secret and recovery codes are stored as hashes. Keep the server secret with any full database backup. Project exports do not include account authentication data. Authentication failures are limited per account and source address for five minutes, and this limit survives service restarts.
