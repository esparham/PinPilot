# Overview

Overview shows workspace totals, favorite devices, running workflows, and recent activity. Use the sidebar to work on hardware, data sources, recordings, or automations.

![PinPilot Overview with workspace totals and mock hardware status](../../../public/help-images/overview.png)

*Overview with a mock button and LED.*

## Read the workspace status

- Use the device and automation summaries to spot when a workspace is still empty or a workflow needs attention. Open the corresponding sidebar section to inspect or edit an item.
- **GPIO runtime** shows the board profile and GPIO mode. **Mock mode** uses simulated pins. **Hardware mode** uses the configured system driver.
- **Live** indicates a connected Socket.IO session. If the badge shows offline or connecting while pages still load, reload once and check the reverse proxy or backend logs in [Diagnostics](diagnostics.md).
- **Workflow MQTT** shows the broker connection used by workflow triggers and actions. Select it to open the [broker settings](settings.md#workflow-mqtt).

## Find where to work

Select **Search** in the header or press **Ctrl+K** or **Cmd+K**. Type a section, device, or automation name. Use the arrow keys to select a result and press **Enter** to open it. For how-to articles, select **Help** or use **Page help** to open the current section's chapter.

## Follow an event

Trigger a known event, such as a button press in mock mode, and look for the matching entry in the activity feed. If the event arrives but an expected automation fails, open the workflow's **Run history** for its inputs, result, and error. The activity feed helps correlate events. [Output history](history.md) is where you deliberately record and inspect device values over time.
