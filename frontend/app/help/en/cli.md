# Command-line tools

Use `pinpilot` over SSH or in shell scripts to check the running service, transfer project configuration, and run manual workflows. Installed systems provide the command after installing or upgrading PinPilot. From a source checkout, replace `pinpilot` with `.venv/bin/python -m backend.cli` and run it from the repository root.

## Connect to the service

```sh
pinpilot status
pinpilot --username admin doctor
pinpilot --username admin workflow list
```

`status` reports public service health, version, and GPIO mode without signing in. Other service commands require `--username` and prompt for your password with hidden input. They use a temporary session and sign out afterward. They do not need `sudo` or direct database access.

The default service URL is `http://127.0.0.1:8000`. Set `PINPILOT_URL` or pass `--url` before the command to select another service. Use HTTPS for remote sign-in; certificate verification stays enabled. Put global options before `status`, `doctor`, `project`, or `workflow`.

```sh
pinpilot --url https://pi.example.test --username admin workflow list
pinpilot --timeout 120 --username admin workflow run WORKFLOW_ID
```

`--timeout` sets the timeout for each HTTP request in seconds; the default is 60. If an import or workflow run times out, check the workspace or run history before retrying: the service may still complete the operation.

For scripts, `--password-stdin` reads the password from the first line of standard input. When 2FA is enabled, the CLI also prompts for an authenticator or recovery code. Pass `--code-stdin` to read that code from standard input; with `--password-stdin --code-stdin`, put the password on the first line and the code on the second. Codes are never accepted as command arguments. Supply secrets through your secret manager or a protected file, rather than a command argument. JSON results go to standard output; failures go to standard error. Exit status is zero on success, one on operational failure, and two for invalid command syntax. No login password or session is saved to disk.

## Diagnose an installation

`pinpilot --username admin doctor` checks the health endpoint, authenticated board access, device listing, and Workflow MQTT status. It reports the board model, device count, and IDs of unavailable devices or devices with sensor errors. Connected and disabled MQTT count as healthy. Connecting, disconnected, and unavailable MQTT return exit status one.

These checks describe the running service. They do not test physical wiring, every GPIO pin, or every Linux permission. For a service that cannot start, use `systemctl status pinpilot` and `sudo journalctl -u pinpilot -f`. See [Diagnostics](diagnostics.md).

## Export and import a project

```sh
pinpilot --username admin project export project.json
pinpilot --username admin project import project.json --dry-run
pinpilot --username admin project import project.json --yes
```

Export creates a new JSON file and refuses to overwrite an existing file. Omit the filename, or use `-`, to write JSON to standard output. The export uses the same configuration format as the Settings project transfer. It excludes saved credentials and sensitive configuration; it is not a full database or run-history backup. Review custom text and scripts before sharing an export.

Import adds the project to the running workspace. Preview with `--dry-run` first to see validation errors, missing plugins, and plugin version differences. The preview returns exit status one for errors or missing plugins. Pass `--yes` to perform the import. Imported workflows and state machines remain paused until you start them in the UI. Pin conflicts and duplicate names must be resolved first.

To reuse existing devices, pass `--mapping mapping.json` to both preview and import. The mapping file is a JSON object whose keys are exported device IDs and whose values are existing destination device IDs. Use the Settings project-transfer UI if you prefer selecting these mappings visually.

## Run a workflow

```sh
pinpilot --username admin workflow list
pinpilot --username admin workflow run WORKFLOW_ID
```

The list includes workflow IDs, draft names, and whether each workflow is enabled. Run accepts an ID from that list and executes the published version of an enabled manual workflow. Device-event, scheduled, and webhook triggers keep their normal trigger behavior. Draft-only and paused workflows cannot run through this command. A run can operate real hardware and external services. Its JSON result includes step results; a failed run returns exit status one.

## Recover administrator access

Local administrator commands work even when the service is stopped:

```sh
sudo pinpilot admin init
sudo pinpilot admin list
sudo pinpilot admin reset-password
sudo pinpilot admin reset-2fa --yes
```

Use `--db /absolute/path/to/pinpilot.db` before `admin` for a custom database. `--db` applies only to these local commands. See [account recovery](settings.md#account) for password-reset behavior.

Password reset preserves enabled 2FA. `admin reset-2fa --yes` removes a lost authenticator and its recovery codes, keeps the password, and revokes sessions. See [two-factor authentication](settings.md#two-factor-authentication).
