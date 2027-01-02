# Automations

An automation starts with a trigger and runs the steps that follow it. The editor keeps a draft while the published revision handles live runs.

![Automation canvas connecting the Pressed trigger to a Toggle action](../../../public/help-images/automations.png)

*Select a step to open its settings. Use an output’s **+** control to add a step.*

Select **Workflows** in Automations and use **Search workflows** to find a workflow by name. Open it to edit and test its draft or view **Run history** above the canvas.

For automations that depend on a persistent current state, see [State machines](state-machines.md).

## Build a first workflow

1. Open **Automations → Workflows → New workflow** and name the draft. Select the trigger card and choose **Manual**.
2. Use **+** after the trigger to add a step. Choose a device and action, for example **Demo LED → Toggle** from [Getting started](getting-started.md). Continue to the step settings.
3. Select **Run to here** and inspect **Output**. Select **Done** and publish the workflow.
4. Select **Run now** from the editor or list. Open **Run history** and confirm the run succeeded. A manual workflow is a useful starting point for testing steps before you switch to a live trigger.

## Arrange and connect steps

Drag any step to move it. **Save draft** keeps the new positions. Drag the canvas background to pan, use the zoom controls, or select **Fit to view** to bring all steps back onscreen.

Drag from a step’s output to another step to change that step’s incoming connection. Drag an output onto empty canvas and pick a step to place it at the drop point. Branching steps have a labeled output for each route. To insert a step on an existing connection, select one of its steps and use the **+** on the wire.

## Choose a trigger

Select **Edit trigger** above the canvas to rename the first step or update its settings. To replace it, select **Change trigger**, choose a new trigger, and select **Replace trigger**. Save the draft to keep the change and publish it when you want it to take effect on live runs.

- **Manual** runs on demand. A device trigger runs when a selected event, such as **Pressed**, occurs.
- **Subworkflow inputs** starts when another workflow calls it and supplies named input values. See [Reuse a workflow](#reuse-a-workflow).
- **Schedule** supports fixed intervals or local calendar times with an IANA timezone. Add an HTTP, file, or sensor read action after **Schedule** to run it periodically. A monthly date absent from the month is skipped. Missed times during downtime and nonexistent spring clock times are skipped. A repeated autumn time runs once.
- **Sensor threshold** watches a numeric output. Choose a condition and tune the minimum duration and reset threshold to avoid rapid retriggering near the limit. An active threshold trigger requests measurements from read-based sensors according to its sampling interval.
- **MQTT message received** uses an exact topic and exposes text and parsed JSON when available. Choose whether to receive retained messages. Configure the broker in [Settings → Workflow MQTT](settings.md#workflow-mqtt).
- **Webhook received** accepts a JSON object in an HTTP POST. Publish and start the workflow, open **Webhook connection**, and use the URL and **Show token** value. Send the token as `X-PinPilot-Token`. A successful run returns HTTP 204. You can reuse the latest request as a draft sample. Keep its token private.
- **On form submission** starts a live run with answers from a shared form. See [Publish a workflow form](#publish-a-workflow-form).

For device triggers, capture an event, enter sample JSON, or continue without a sample. Later steps can bind only to values declared by earlier steps or available from a sample or test.

## Publish a workflow form

1. Choose **Integrations → On form submission** in the trigger editor, then select **New form** or choose a saved form. The same form can also be selected in a **Wait for action** step.
2. Enter a title and add fields. Set labels, required answers, and choices as needed. Expand the editor to see the live preview alongside the design. In the compact editor, use **Design** and **Live preview** to switch views. **Edit trigger sample** lets you try payload values in the workflow, and **Back** returns to the form design.
3. Choose **Anyone with the link** or **Signed-in PinPilot administrator** under **Respondent access**. Use **Save form draft** to finish the trigger configuration before publishing, or choose **Publish form** when the form is ready.
4. Publish the form, apply the trigger settings, and publish and start the workflow. Open **Edit trigger** and use **Copy link** beside **Published form link**. Each accepted submission starts a run.
5. In later steps, bind answers from the trigger's `payload`. PinPilot keeps the field's output key when you rename its label.

![Expanded form designer with field settings on the left and a live respondent preview on the right](../../../public/help-images/workflow-form-designer.png)

Use **Unpublish and revoke links** in the form designer to stop sharing the form. A shared link needs a PinPilot address the recipient can reach. For public forms, set the server's optional `PINPILOT_FORM_ORIGIN` to use a separate HTTPS origin.

## Pass values between steps

Select a step to open its settings. Use **Input data**, **Step settings**, and **Output** to switch views. On a wide screen, select **Expand step settings** to see all three together. Expand an input in **Step settings**. Use a fixed value, select **From a step**, or drag a field from **Input data** on the left. The immediate predecessor opens first. Use **Earlier step** to choose another step on the same path. Test the current step to see its result in **Output** on the right. Use **Build object** to assemble an object from constants and prior outputs. For example, take the `temperature` result from **Send request** and bind it into the JSON body of a later action. Use **Show result** to inspect the assembled value.

![The Toggle step open in the settings sidebar alongside the workflow canvas](../../../public/help-images/automation-step.png)

A webhook send or MQTT publish action can also consume prior outputs. Use **Send webhook** for HTTP POST and **Publish MQTT message** for an exact topic. A webhook response outside the 2xx range fails the step. Testing sends the request or publishes the message.

## Reuse a workflow

A subworkflow packages a sequence of steps into one callable step. Each calling workflow can provide its own inputs and use the returned outputs in later steps.

### Create and publish a subworkflow

1. Open **Automations → Workflows → New workflow**, name the workflow, and select **Subworkflows → Subworkflow inputs** as its trigger.
2. In **Input defaults (JSON object)**, enter the names and default values of the inputs you want to expose. For example, `{"message": "Hello"}` defines an input called `message`. Apply the trigger settings.
3. Add the steps that perform the reusable work. Choose **From earlier step** to bind an input to a trigger field such as `payload.message`.
4. Add **Logic & data → Return outputs**. Enter a field name such as `text`, select **Add field**, and bind its value to an earlier step's output. Add a field for each value the caller needs.
5. Select **Test whole workflow** to check the draft using its default inputs. To try other values, open the trigger and select **Edit trigger sample**. Inspect the returned fields, then select **Publish**.

A subworkflow has one **Return outputs** step outside any **For each** loop. Successful execution must reach that step. Leave its field list empty if the caller needs no output values.

### Call a subworkflow

1. Open another workflow and use **+** where you want the reusable work to run.
2. Choose **Subworkflows** and select the published workflow by name.
3. Expand its input fields. Enter fixed values or bind outputs from earlier steps. An input you leave at its default uses the value defined in the subworkflow.
4. Test the call step and inspect its output. Later steps can bind to the named returned fields, for example `result.text`.
5. Publish the calling workflow. Repeat these steps in other workflows to reuse the same subworkflow with different inputs.

Calls use the latest published revision of the subworkflow. Saving its draft leaves existing callers on the published revision until you publish the changes. For live calls, keep the target subworkflow started. It can call other published subworkflows, and PinPilot rejects circular references.

Draft tests of a calling workflow execute the published subworkflow and can perform its actions. Use mock hardware and disposable destinations when testing. If a nested step fails or execution never reaches **Return outputs**, the call fails as well.

For a published run, open the caller's **Run history**, expand the call step, and select **View subworkflow run** to inspect the nested steps and their results. The call records the subworkflow revision used for that execution. Each subworkflow also has its own run history.

## Add branches and transforms

- **If** can compare values using **All rules match** or **Any rule matches**, or use `function condition(data)` with a boolean return. Bind values into **Data for JavaScript**.
- **Switch** evaluates cases in order. **Default** handles a value that matches none of them.
- **Transform** runs `function transform(data)` and exposes the JSON result as `result.value`.
- **For each** accepts up to 100 items. **For every item** exposes `result.item` and the zero-based `result.index`. **After the loop** runs after successful completion and can use `result.count` and `result.iterations`. A failed item stops the loop. Use **Run to here** for tests inside it.

## Wait for action

Add **Logic & data → Wait for action** and use **Wait for** to choose a **Device event** or **Form submission**. Set **Timeout in seconds** to at least 1 second, or select **No timeout**. Connect later steps to **Event received** or **Timed out**. Steps on the received path can bind fields from the wait step's `payload`.

When a published run reaches the wait, the editor shows what it is waiting for and any time remaining. You can leave the editor and return while it waits. Use **Cancel run** to end it early. A workflow with a wait for action runs one live instance at a time and skips overlapping triggers.

To test a branch, open **Event wait test settings** and supply a sample event or form response as a JSON object. With a timeout configured, you can also choose **Simulate timeout**. The wait resolves immediately during the draft test, and the other steps in the test still execute.

### Wait for a device event

Select the device and event after the step that starts the operation. The wait listens for events that arrive after the step starts. A device-event wait is interrupted if PinPilot restarts.

### Wait for a form submission

Select a published form in the wait step of a top-level workflow. When the run reaches the wait, open its step editor and copy the **Single-use form link**. One accepted submission resumes that run. Pending form waits and their links survive a PinPilot restart.

## Test, publish, and pause

**Run step** uses available draft samples. **Run to here** executes the selected path up to that step. Both can change hardware, write files, send requests, or perform other real operations. Use mock hardware and disposable destinations during development.

In a step editor, choose an earlier step in the output panel and select **Run to** followed by its name. The test stops at that earlier step and displays its output for binding. For a trigger, use **Use sample**.

Use **Save draft** in the step footer to save workflow edits, including input values and bindings. Plugin forms can show **Save changes**. A workflow-local HTTP source has **Request**, **Response**, and **Review** controls under **Step settings**. For a shared HTTP source, use **Copy to this workflow** to edit a workflow-local copy.

Use **Go to next step** in the footer to open a connected step or choose among its branches. Open the **…** actions menu and select **Remove step** to remove the current step. Select **Done** to return to the canvas.

Pin a sample to reuse an output in draft tests. Publish the draft to make its changes live. Published runs use fresh outputs. Use **Stop** to suspend live triggers and **Start** to resume the published revision. When a binding fails after editing a device, rerun the source step, inspect its current result, and select the field again.

## Show selected results

1. Use **+** where you want to capture a value, then select **Logic & data → Show result**.
2. Select an earlier step’s output under **Output to show**. You can also click a field under **Input data** or drag it onto **Output to show** or the **Output** pane.
3. Select **Test whole workflow** and look under **Results** below the canvas. For a published run, open **Run history**, select the run, and look under **Results** above the step details.

Give each **Show result** step a descriptive name so you can find its value in **Result to view**. Inside **For each**, the same picker lists one entry per item that reaches the step.

![Run history showing a captured greenhouse reading from the second loop item](../../../public/help-images/workflow-results.png)

## Inspect runs and restore a revision

In **Run history**, select a run to inspect its status, step inputs, results, errors, and available script output. **Replay in draft** uses recorded inputs and fixtures without invoking device actions. Replace missing or redacted values and provide any fixtures the draft needs. Replay tests the current draft.

Use **Published revisions** in the run history panel to restore a previous revision. Restoration retains the current draft and the stopped or running state. Verify the active revision and test the next run.
