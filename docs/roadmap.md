# PinPilot implementation roadmap

Ship diagnostics first, then build a complete sensor-automation release around scheduling, history, thresholds, and starter projects. Follow with workflow recovery, project portability, and MQTT. Each milestone should be usable on its own.

## 1. Backend diagnostics and production script runtimes

- Add **Settings → Diagnostics → Backend logs** with timestamps, severity and logger filters, text search, expandable tracebacks, and a live tail that can be paused. Use a bounded buffer of PinPilot application logs and fetch new entries through the authenticated API. Keep the Activity feed focused on device events, workflow runs, and webhooks.
- Redact credentials and sensitive fields before entries reach the browser. Render messages as plain text and bound the size of individual entries. Document `sudo journalctl -u pinpilot -n 50 --no-pager` for startup failures, prior service runs, and times when the UI is unavailable. The first version’s in-app buffer resets with the process and starts collecting when the logging handler initializes.
- Add read-only runtime status in Diagnostics and beside the script runtime picker. Distinguish **available**, **disabled by host configuration**, and **executable unavailable** where applicable. Check Node.js on the service’s `PATH` and report Python from PinPilot’s virtual environment.
- Keep QuickJS as the default. Document enabling only the trusted runtime needed with `sudo systemctl edit pinpilot`. Add the corresponding setting under `[Service]`, then run `sudo systemctl restart pinpilot` and check Diagnostics. Document that the drop-in survives installer updates and where runtime dependencies are installed. Trusted scripts run with the `pinpilot` service account’s permissions.

  ```ini
  [Service]
  Environment=PINPILOT_ENABLE_NODE_SCRIPTS=1
  Environment=PINPILOT_ENABLE_PYTHON_SCRIPTS=1
  ```

**Acceptance** — A signed-in admin can inspect a plugin load error and pause the log tail. An unauthenticated client is denied access, a test credential is redacted, and runtime status reflects the service’s configuration after restart.

## 2. Scheduled workflows

- Add interval, daily, and weekly schedules to the workflow editor. Store the schedule with the published revision, show the next run and timezone, and pass the scheduled timestamp through the trigger payload.
- Dispatch through the existing workflow engine and Run History. Register schedules at startup and refresh them on publish, pause, resume, and delete. Persist the last claimed occurrence so a restart cannot dispatch it twice.
- Skip missed occurrences after downtime. For a daily schedule, skip a local time that disappears during a daylight-saving transition and run once if the local time occurs twice.

**Acceptance** — Both trigger types appear in Run History, edits to a draft leave the active schedule intact, and one published occurrence runs at most once across a restart. A paused workflow stays paused after restart.

## 3. Sensor history and threshold triggers

- Let users opt in per numeric device port. Store sampled values with timestamps and units, use a bounded sampling rate and retention window, and add 24-hour and 7-day charts to device details. Represent missing samples as gaps. Provide a workflow action that records a numeric reading into the same history so a scheduled workflow can set the sampling cadence.
- Add **Crosses above** and **Crosses below** triggers with a minimum duration and a separate reset threshold. Evaluate them from live readings independently of whether storage is enabled. Reset the duration check if readings become stale, and emit one event per crossing until the trigger re-arms.
- Reuse the existing telemetry and workflow event paths. Include the reading, unit, and threshold in the trigger payload so users can bind them to a downstream action.

**Acceptance** — A user can chart a week of temperature data, trigger one alert after a sustained rise, and observe the trigger re-arm after the reading drops below the reset point. Unavailable readings do not complete the duration check.

## 4. Starter projects and wiring guidance

- Add editable recipes for a button-controlled light, a PIR-triggered night light, and a temperature logger that samples on a schedule and shows readings in history.
- Guide users through device assignment, GPIO ownership checks, and a test run before publishing. Use the selected board’s existing header map for physical pin numbers and BCM labels. Offer simulated input wherever the current mock drivers support it.
- The light recipes can ship independently. The temperature logger depends on scheduling and sensor history.

**Acceptance** — A new user can select a recipe, identify the right pins for their board, resolve an occupied pin, test the workflow, and publish it from the existing editor.

## 5. Workflow replay, script output, and rollback

- Add **Replay in draft** to Run History. Prefill captured inputs, identify the original revision, and ask for replacement values when inputs were redacted or are missing. Use recorded outputs or fixtures for steps with side effects, including hardware writes, outbound requests, and trusted scripts. Make live execution a separate action.
- Add bounded `print()` and `console.log()` capture for Node.js and Python script steps. Keep the diagnostic output separate from returned JSON, redact it before display, and retain the existing execution timeout. Show output on the corresponding workflow attempt.
- Store a bounded history of published revisions. Show the revision and publish time, validate its device and action references, and restore it as a new published revision while preserving the current pause state. Keep any unsaved draft available to the user.

**Acceptance** — A user can reopen a failed run, replay a step with recorded inputs without repeating an external action, inspect script output, and restore a working revision.

## 6. Project export and import

- Define a versioned export for workflows and device configuration with a plugin dependency list. Exclude credentials, webhook tokens, run history, and sensor readings. Identify fields that need to be re-entered on the destination.
- Preview imports before applying them. Let users map references to existing devices, assign free pins, and resolve missing or incompatible plugins. Validate the remapped workflow graph and import workflows paused.
- Apply the import as a unit where possible and clean up newly allocated resources if activation of a device fails. Make the result clear enough to retry from the same file.

**Acceptance** — A project exported from one board can be imported onto another with different pin assignments. A failed import leaves existing workflows and devices usable, and imported workflows remain paused until explicitly enabled.

## 7. MQTT integration

- Start with one broker connection, an **MQTT message received** trigger, and a **Publish MQTT message** action. Surface connection status and recent errors in Diagnostics, and keep broker credentials out of project exports.
- Support text and JSON payloads, reconnect and resubscribe after a broker outage, and make handling retained messages explicit. Default to ignoring retained messages for triggers so reconnecting does not rerun old actions.

**Acceptance** — A local device can publish a message that triggers a PinPilot workflow, which then publishes a result. The workflow receives new messages after a broker restart without firing on a retained message by default.

## Release checks

- Run the existing backend tests and frontend production build. Add focused coverage for scheduling across restarts, expired sensor samples, replay side effects, and import rollback.
- Upgrade an existing SQLite database in a test install and verify that configured devices, published workflows, and history still load.
- Verify the main paths in mock mode and on a Raspberry Pi running the packaged systemd service. Check the new UI in English and German.
