# Data sources

Data sources bring values into PinPilot or perform actions without a GPIO pin assignment. A source may publish outputs, emit events, accept actions, or expose several of these capabilities.

![Data sources with a configured system clock and live output fields](../../../public/help-images/sources.png)

*The clock publishes values that workflows and Output history can use.*

## Add and test a source

1. Open **Data sources → Add a data source** and choose a type. Enter a recognizable name and complete its settings. A source may show **No setup options declared** when it needs only a name.
2. Use the source's preview or sample control when offered. Check the output names, types, and values before saving.
3. Save the source and find its card under **Your sources**. Expand its outputs or run a supported action to verify it. Use **Edit** to adjust the configuration.
4. In [Automations](automations.md), choose the source's event as a trigger or its action as a step. Bind its declared result fields into later steps. A source created only inside a workflow stays in that editor.

Options are saved configuration. Outputs are current published values. Actions are commands you can run. Events signal occurrences, such as a completed request. A workflow action can also return a result even when a value is never published as a live output.

## Map an HTTP response

For a local test, run this on the machine that runs the backend. The example uses its loopback interface and creates a sample JSON file in a temporary directory.

```sh
pinpilot_example_dir=$(mktemp -d)
printf '%s\n' '{"reading":{"enabled":true,"temperature":21.5}}' > "$pinpilot_example_dir/reading.json"
python3 -m http.server 8765 --bind 127.0.0.1 --directory "$pinpilot_example_dir"
```

1. Add **HTTP request** and set the URL to `http://127.0.0.1:8765/reading.json`, with method **GET**. Set polling to zero if you want to send requests on demand.
2. Fetch a preview. Map `/reading/enabled` to a boolean output named `enabled` and `/reading/temperature` to a number named `temperature`. These paths are JSON Pointers. You can also use a JavaScript transform to produce the result fields.
3. Save and send a request. Verify the status and the mapped values. In Automations, use **Send request completed** to start a workflow, or **Send request** as a step and bind a mapped field from its result.
4. For a service that requires authentication, configure it for the intended host and use a credential where the editor offers one. Check the URL, status, response body, and mapping if an output is missing. Stop the local test server with **Ctrl+C**.

For invocation-specific URLs, headers, query strings, and request bodies, see [HTTP request bindings](https://github.com/esparham/PinPilot/blob/main/docs/plugin-protocol-v2.md#pass-event-data-into-an-http-request).

## Read and write files

- **File reader** reads a file the PinPilot service account can access. Start with a temporary JSON file formatted as in the HTTP example, enter its path, and use **Read file** or the preview to verify the mapped output. Set polling to zero for on-demand reads. Check the file format and service account permissions if the read fails.
- **File logger** appends workflow data to a configured file using its write action. Use a disposable destination, bind a value from a previous step, and test the action. Confirm the new line in the file and inspect the action result before publishing. The service account needs write permission to the destination.

## Run a script

Choose **Script**, select **QuickJS**, and enter a function that returns JSON-compatible data.

```js
function run(input) {
  return { doubled: (input?.value ?? 0) * 2 }
}
```

Save the source, add its **Run script** action to a manual workflow, and set **Script input** to `{"value":21}`. Run the step and inspect the result for `doubled: 42`. You can bind the result in later steps after a successful test. QuickJS is the default JavaScript runtime. Trusted Node.js and Python runtimes are optional host features. Check [Diagnostics](diagnostics.md#check-script-runtimes), and keep credentials out of script output.

## Generate text with AI

1. Add an **AI generation** source and select a provider. Choose an **API key** from **Settings → Credentials**. A local OpenAI-compatible server can run without a key if it allows unauthenticated requests.
2. Select **Load models**, then search for and select a model. You can also enter a **Model ID** manually.
3. Use **System instructions** for guidance that applies to every request, such as a response format. Set a **Default prompt** for source previews and steps that leave their own prompt blank. Use **Run preview** to test the default prompt with the provider.
4. In an automation, add **Generate with AI** after the step whose result you want to use. Set **Step prompt** to something like `Summarize the reading in one sentence.` In **Step inputs**, choose an earlier step and select **Run to** followed by its name to see a sample result. Click the output you want to use. PinPilot fills **Context for the prompt** and appends the value to the prompt as JSON at runtime. To use the output as the entire prompt, select **Step prompt** under **Send clicked output to** before clicking the output. To pass several named values, select **Build object** in the context field and use **From a step** to bind each entry.
5. Select **Use default prompt** to clear the step’s prompt override and inherit the source’s current default. **Clear context** removes the context binding. Select **Continue to test**, then **Run earlier steps too → Run to here** to test with a fresh result. Use the generated text or parsed JSON in a later step.

The AI result includes `text`, `json`, and `model`. The `json` field contains the parsed response when the entire reply is valid JSON. It is empty for ordinary text or JSON wrapped in Markdown code fences.

## Choose other built-in sources

- **System clock** publishes time, date, and timestamp fields. Use it for time values in an action or to try [Output history](history.md).
- **CPU temperature** reads the host's available temperature sensor. Check sensor availability on the host if no value appears.
- **Result Viewer** appears as **Show result** in Automations. Use it to display an earlier output, an HTTP response body, or a built object in a draft test or published run.
