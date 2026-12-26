# Diagnostics

Open **Diagnostics** for script runtime status, Workflow MQTT connection status, and recent backend logs.

![Diagnostics showing script runtimes, MQTT status, and backend log controls](../../../public/help-images/diagnostics.png)

*Diagnostics in a mock workspace.*

## Check script runtimes

Use **Script runtimes** to confirm your chosen runtime is available before testing a Script source. QuickJS is the default. Node.js and Python require the corresponding runtime to be available and enabled by the host. Check `PINPILOT_ENABLE_NODE_SCRIPTS` or `PINPILOT_ENABLE_PYTHON_SCRIPTS` in the service environment, then restart after changing it. Both trusted runtimes run with the service account's access. Check a failed step's runtime error and script output in its run history.

## Check MQTT

Check **Workflow MQTT** for the active connection and any broker error. Open [Settings → Workflow MQTT](settings.md#workflow-mqtt) to edit the broker details or use **Test connection**. If the broker is unreachable, check its host, port, and TLS settings. If the broker rejects the login, check the username and password.

If the broker is connected but a trigger does not fire, confirm the exact topic and retained-message option. PinPilot ignores messages published by its own connection, so use a separate client to send a test message.

## Read backend logs

Reproduce the issue and note its time. In **Backend logs**, filter by severity, logger, or search text. Pause the live tail to keep the entries in view, expand a traceback if available, then resume or refresh.

- For a disconnected device, check the board profile, pin claims, driver or device permissions, and live connection.
- For a failing workflow, inspect the matching run first, then correlate its time and error with the backend log.
- For a plugin load error, check the package's validation output, runtime dependencies, and any host driver mentioned in the log.

## When the UI is unavailable

Use these commands on a systemd installation.

```sh
systemctl status pinpilot
sudo journalctl -u pinpilot -n 50 --no-pager
```

The in-app log retains up to 5,000 redacted entries for seven days, including across service restarts. Use **Load older logs** for earlier entries. The system journal has its own retention policy. If the service is running but clients cannot connect, check the server address, port, and reverse proxy. For local development, inspect the backend terminal. Review logs and remove any sensitive values before sharing a reproduction.
