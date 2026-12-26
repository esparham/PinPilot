# Diagnostics

Open **Diagnostics** for script runtime status, MQTT connection status, and recent backend logs.

![Diagnostics showing script runtimes, MQTT status, and backend log controls](../../../public/help-images/diagnostics.png)

*Diagnostics in a mock workspace.*

## Check script runtimes

Confirm your chosen runtime is available before testing a Script source. QuickJS is the default. Node.js and Python require the corresponding runtime to be available and enabled by the host. Check `PINPILOT_ENABLE_NODE_SCRIPTS` or `PINPILOT_ENABLE_PYTHON_SCRIPTS` in the service environment, then restart after changing it. Both trusted runtimes run with the service account's access. Check a failed step's runtime error and script output in its run history.

## Check MQTT

PinPilot connects to one MQTT 5 broker. Set `PINPILOT_MQTT_HOST` in the service environment, add credentials if required, and configure `PINPILOT_MQTT_TLS=1` for TLS with the system trust store. The default ports are 1883 for TCP and 8883 for TLS. Use `PINPILOT_MQTT_PORT` to override the port.

After restarting, check **MQTT broker** status. If it cannot connect, check that the host and port are reachable and match the TLS settings. If it is connected but a trigger does not fire, confirm the exact topic and retained-message option. PinPilot ignores messages published by its own connection, so use a separate client to send a test message.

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
