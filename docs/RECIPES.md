# PinPilot recipes

Use these examples with the [workspace guide](../frontend/app/help/en/README.md).

## Generate text with AI in a workflow

Save an API key in **Settings → Credentials**, then add **AI generation** from
**Data sources** or the automation action picker. Choose OpenAI, Anthropic, Google
Gemini, OpenRouter, or a local OpenAI-compatible provider, and enter the model
ID. For Ollama on the PinPilot host, use `http://127.0.0.1:11434/v1` and an
installed model ID. A local server can run without a key.

Enter a default prompt to preview the source. In an automation, use **Generate
with AI** to set or bind a prompt and optionally pass data from earlier steps
as JSON context. Later steps can bind to **Generated text**, **Parsed JSON**
when the entire answer is valid JSON, or **Model**. Previews and workflow tests
send real requests to the configured provider.

Saved credentials also work as bearer tokens, Basic authentication passwords,
and API keys in **HTTP request** sources, and as bearer tokens in **Send
webhook** steps. Replacing a secret in Settings updates all its references.
Credential values are encrypted using a key derived from the PinPilot secret
key. Keep that key with your database backup. Project exports carry credential
references, so select destination credentials when moving to another host.

## Run inline scripts

Add **Script** from **Data sources** or the automation action picker. Define
`function run(input)` in JavaScript or `def run(input)` in Python. The
function receives the fixed or bound JSON value in the step's **Script input**.
An empty input or a standalone preview passes JSON `null` (`None` in Python).
Each key in the returned object or dictionary becomes an output for the run.

Keep `run(input)` in the **Main** tab. Use **+** in the tab bar to add up to
10 helper files. Each runtime has its own helper files.

- QuickJS runs `.js` helpers in the displayed order in the same scope as the
  main script. Call their functions directly. The combined code can contain
  up to 20,000 characters.
- Node.js supports relative imports such as `import { parse } from './helpers.mjs'`.
  Use `.mjs` for ES modules or `.cjs` for CommonJS.
- Python imports `.py` helpers by module name, for example
  `from helpers import parse`.

The default QuickJS runtime executes sandboxed JavaScript. Choose **Node.js**
in the same editor to use `require()`, `import`, Node APIs, and asynchronous
`run(input)` functions. Enable it on the host with
`PINPILOT_ENABLE_NODE_SCRIPTS=1` in the backend environment. For systemd,
add the setting through `sudo systemctl edit pinpilot` and restart the service.

```ini
[Service]
Environment=PINPILOT_ENABLE_NODE_SCRIPTS=1
```

Node.js scripts run with the service account's filesystem and network access.
Use this mode for code and packages you trust. Install dependencies in the
Node script directory beside the database, `/var/lib/pinpilot/script-node`
for the default service installation. Set `PINPILOT_NODE_SCRIPT_DIR` to use
another writable directory.

```sh
sudo install -d -o pinpilot -g pinpilot -m 0700 /var/lib/pinpilot/script-node
sudo -u pinpilot npm install --prefix /var/lib/pinpilot/script-node <package>
```

Choose **Python (trusted code)** to run a Python script. Set
`PINPILOT_ENABLE_PYTHON_SCRIPTS=1` in the backend environment. On systemd,
add `Environment=PINPILOT_ENABLE_PYTHON_SCRIPTS=1` under `[Service]` in the
service override and restart PinPilot.

```python
from statistics import mean

def run(input):
    numbers = input["numbers"]
    return {"average": mean(numbers), "count": len(numbers)}
```

Python runs in a separate process under the service account, with access
to its files and network. Use it for code and packages you trust. Install
any third-party packages in the Python environment used to run PinPilot.
Relative file paths resolve from the `script-python` directory beside the
database by default. Set `PINPILOT_PYTHON_SCRIPT_DIR` to change it.

Use **Diagnostics** or the status beside the runtime picker to
check availability. The installer leaves both trusted runtimes disabled.
Enable the flags you need in the systemd drop-in, which survives reinstalling
PinPilot. For manual deployments, set the same variables in the backend
process environment.

Workflow runs include bounded Node.js and Python console output in the
corresponding step. Keep credentials out of `print()` and `console.log()`.

## Record and inspect output history

1. Open **Output history** and choose a hardware device or data source, then
   choose its output. The URL saves the device, output, and time range so you
   can bookmark that view.
2. For sampled outputs, enter a **Recording interval (seconds)** from 1 to 3,600
   and select **Save**. The default is 60 seconds unless the plugin supplies
   a polling interval. When the input shows a plugin default, leave it blank
   to use that cadence. Published outputs record each new publication, such as a
   completed HTTP response or a successful file write.
3. Use the labeled **Start recording** or **Stop recording** icon. The toolbar
   shows the current recording status. Use **Refresh** to check for new
   readings. **Delete readings** asks for confirmation before clearing the
   selected output's stored samples across all dates. An active recording
   continues collecting readings afterward.
4. Open **Recorded values** to browse pages of 25 readings with **Older** and
   **Newer**, including text and JSON values. **Back to latest** returns to the
   live page. Published readings show milliseconds. PinPilot retains readings
   for seven days.
5. For numeric outputs, hover or tap a chart point, or focus the chart and use
   the arrow keys to inspect its timestamp, value, and unit. **Zoom to recorded
   period** fits the time axis around the collected readings. Dense charts
   retain the endpoints and extremes of each time bucket.

A workflow can also use **Record numeric output** to collect a numeric value
during a published run.

## Automate and diagnose

- Use **Schedule** for fixed intervals in seconds, minutes, or hours, or for
  a daily, weekly, or monthly run at a local time in an IANA timezone. Monthly
  schedules skip months that lack the selected day. PinPilot skips
  occurrences during downtime and skips nonexistent local times in spring.
  It runs once for repeated local times in autumn.
- Threshold triggers evaluate live readings and support a minimum duration and
  a reset threshold.
- In **Run history**, replay a failed step with recorded inputs and fixtures
  without invoking device actions. Restore a previous published revision
  while keeping the current draft and pause state.
- Under **Settings → Project transfer**, export device, workflow, and state machine
  configuration. Review the file before sharing it, especially inline code
  and free-form text. On import, remap devices or pins and re-enter credentials
  as needed. Published workflows and state machines arrive paused.
- **Diagnostics → Backend logs** keeps up to 5,000 redacted entries from the
  last seven days in the PinPilot database. The logs survive service restarts.
  Use **Load older logs** to see earlier retained entries. For service output
  when the UI is unavailable, use `sudo journalctl -u pinpilot -n 50 --no-pager`.

## Wait for a confirmation button

In mock GPIO mode, add an LED named **Ready LED** and a push button named
**Confirm** under **Hardware**. Add a **File logger** under **Data sources**.

1. In **Automations**, create a workflow with a **Manual** trigger. Add the
   action that turns on **Ready LED**.
2. Add **Wait for event** after that action. Choose **Confirm** as the device
   and **Pressed** as the event. Set **Timeout in seconds** to 30. The
   supported range is 1 to 300 seconds.
3. On the **Event received** branch, turn off **Ready LED**, then use
   **Log a line** to record `Confirmed`. Later steps can bind to the wait
   step's `payload` fields, such as `payload.value` for the button press.
4. On the **Timed out** branch, turn off **Ready LED**, then use **Log a line**
   to record `No response`.
5. Publish the workflow and choose **Run now**. After the countdown appears,
   open **Hardware** and hold **Test** on **Confirm** briefly. Return to the
   workflow and check **Run history**. Run it again without pressing **Test**
   to exercise the timeout branch.

Open **Event wait test settings** to try either branch in a draft. Choose
**Supply a sample event** and enter `{"value": true}`, or choose
**Simulate timeout**. Then choose **Test whole workflow**. The wait resolves
immediately in a draft test, and the LED and logger actions still execute.

You can leave the editor and return while a live run is waiting. Choose
**Cancel run** to end it early. PinPilot records a waiting run as
**Interrupted** if the service restarts.

## Store records in SQLite

Add **SQLite Database** in **Data sources** and choose a storage key such as
`sensor-readings`. Sources with the same key share a database. Open the source
to browse a collection, filter by record ID or a top-level JSON field, or add,
edit and delete records. Use a new collection name when inserting its first
record. Each record has an ID, a version and creation and update timestamps.

In **Automations**, select the database source and add **Insert record**.
Bind **JSON value** to an earlier step's output. **Query records** returns rows
and a next cursor for pagination. **Update record** and **Delete record** take
a collection and record ID. Supply the record version to reject a write after
another change. Draft tests roll back each database write independently.

**Create backup** makes a consistent SQLite snapshot. Use a **Schedule** trigger
with **Create database backup** for recurring snapshots. PinPilot retains the
seven newest snapshots per storage key and saves the current database before a
restore. The database lives at `databases/<storage-key>/records.sqlite3`
beside `PINPILOT_DB_PATH`, with snapshots in that database's `backups/`
directory. Copy completed snapshots to another host for recovery from disk
loss. Project transfer carries the source configuration. To move records to
another installation, create or import a source with the same storage key.
Copy the snapshot into its `backups/` directory, preserving the filename
and making it readable by the PinPilot service. Reopen the source and choose
**Restore** next to that snapshot.

## Use webhooks in Automations

Choose **Webhook received** as the trigger, add workflow steps, and publish.
Open the trigger and choose **Webhook connection** for the URL. Select **Show token**. Send an HTTP POST with
the `X-PinPilot-Token` header and a JSON object. Its fields become the trigger
payload. A successfully completed run returns HTTP 204. For workflows that
use **Wait for event**, HTTP 204 acknowledges the trigger immediately. Check
**Run history** for the outcome. Overlapping requests are acknowledged and
skipped while a run is active. Paused workflows reject requests.
In the workflow result viewer, select **Webhook received** to inspect the
request. Add **Show result** to display the payload or another step output
when the run finishes. In **Edit trigger sample**, choose
**Use latest webhook request** to use that payload in draft tests.

Choose **Send webhook** as an action to POST to a fixed HTTP or HTTPS URL.
The body and headers can use earlier step outputs. A non-2xx destination
response fails the action and appears in run history. Workflow tests also
send requests.
