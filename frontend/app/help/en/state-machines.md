# State machines

A state machine remembers its current state. Events move it to a new state when a transition is available and its condition passes. PinPilot saves that state so a service restart can continue where it left off.

## Create a machine

1. Open **Automations → State machines → New state machine**. Name the machine and its initial state, for example **Motion light** and **Idle**.
2. Select **Add state** to create **Lit**. Drag the state cards to arrange the diagram, or focus a card and move it with the arrow keys. Select a state and use **Set as initial state** to choose where the machine starts.
3. Drag the **+** connector on **Idle** onto **Lit** to preselect the destination. Choose **Named event** in the picker and enter `motion` in the transition settings. You can also click **+** and choose the destination under **To**.
4. Add a transition from Lit to Idle, choose **Timeout**, and enter 60 seconds. To extend the timer on repeated motion, add a Lit-to-Lit transition with the same motion event.
5. Use **Save draft** in the sidebar to save the settings, then select **Done** to return to the diagram. Under **Preview event**, select Idle, Named event and motion, then select **Preview event**. Check that the destination is Lit. Preview evaluates conditions without running actions or changing the published machine.
6. Select **Publish**. The first publication initializes the machine in Idle. Use **Send live event** to send motion to the running machine and watch the active state change.

For a real sensor or button, choose **Device event** on the transition, then select the device and event. An ordinary workflow can forward its own schedule, MQTT, webhook or threshold event with the **Send live event** action. Select the destination machine and event name, and supply any payload fields. Testing that workflow previews the action without sending the live event.

## Edit the diagram

The diagram uses the same canvas controls, tiles, picker, and settings sidebar as [Workflows](automations.md#arrange-and-connect-steps). Drag the background to pan, use the zoom controls or **Fit to view**, and drag a state tile or focus it and use the arrow keys to move it. Select a state or transition to open its settings. **Save draft** keeps the settings and layout. **Done** closes the sidebar.

## Add conditions and reusable actions

Select a transition on the diagram or in **Transitions**. Choose **All rules match**, **Any rule matches**, or **JavaScript condition**. Use **Higher priority** and **Lower priority** to reorder transitions. If several transitions match an event, PinPilot takes the first passing transition. A state without a matching transition remains active.

Comparison fields accept JSON values. For example, enter the following binding as the left value to read a numeric event payload field, choose a comparison and enter a number as the right value.

```json
{"$ref":{"step":"event","path":["payload","temperature"]}}
```

JavaScript conditions receive the event context and must return true or false.

```js
function condition(data) {
  return data.payload.temperature > 25
}
```

The context includes `name`, `payload`, `state` (source state ID), `target` (destination state ID), `entered_at` and `elapsed_seconds`. Action bindings also have access to `attempt_id`.

Create and publish subworkflows using [Reuse a workflow](automations.md#reuse-a-workflow). Select a subworkflow for any state's **Entry action** or **Exit action**, or a transition's **Transition action**. Enter JSON inputs or use the event binding format above. Empty inputs use subworkflow defaults. Keep the subworkflow started for live execution.

A transition executes the source state's exit action, its transition action and the destination state's entry action, in that order. A self-transition runs those same phases and restarts the state's timeout. In this example, a Lit entry action could call a subworkflow that turns the LED on, and an Idle entry action could turn it off.

## Publish, pause and inspect history

Saving a draft preserves the currently published definition. Publishing applies the draft and keeps the existing current state if that state is still present. Removing the active state requires confirming a reset on publication.

The published current state appears above the diagram and is marked on the corresponding draft state card. **Stop** pauses event processing. **Start** resumes the machine at its saved state. Timeouts measure time since entry and become eligible once if they expired while PinPilot was offline or paused. A timeout whose condition is false is consumed for that visit.

Open **Transition history** to see completed, failed or interrupted transitions. Each entry shows its source, destination, triggering event and action phases. Select **View subworkflow run** for the recorded results. **Published revisions** lets you restore a compatible earlier revision.

If an action fails or the service stops halfway through a transition, the machine displays a fault. Review the history, check the actual equipment state and use **Start** to resume from the last committed state or **Reset to initial state** to initialize again. Reset runs the initial entry action. A failed initial entry must be reset before the machine can start. Prefer idempotent hardware commands, such as setting an output on or off.

Use mock hardware for live tests. The state and timeout records survive service restarts. Device or named events still in memory at shutdown may be lost.

## Transfer a machine

Project export includes state machine definitions and the workflows and devices they reference. Imported published machines start paused and uninitialized. Install any required Marketplace plugins on the destination, then check the device mappings. Start published subworkflows before starting the state machine. The current state and transition history are local runtime data.
