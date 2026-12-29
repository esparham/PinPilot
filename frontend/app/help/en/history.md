# Output history

Use **Output history** to record and inspect values published by hardware or a data source. Use an automation's run history to inspect a particular workflow execution.

![Output history showing the selected temperature output, its chart, and recording controls](../../../public/help-images/history.png)

*An active temperature recording with demo readings.*

## Start and stop recording

1. Add a device or a [data source](sources.md) with an output. A clock, sensor, or HTTP response field works.
2. Open **Output history**. Choose a device or data source, then choose its **Output**. On a phone, use the **Source** picker. The link preserves the source, output, and time range.
3. For a sampled output, enter a **Recording interval (seconds)** from 1 to 3,600 and select **Save**. If the field shows a plugin default, leave it blank to follow that cadence. The default is 60 seconds when there is no plugin cadence.
4. Select the **Start recording** icon. For a sampled output, allow time for a reading. For a published output, wait for the next publication or trigger one, such as a new HTTP response. Published outputs can record repeated values when the plugin reports them.
5. Select an entry under **Running recordings** to jump to that output. On a phone, open the running recordings count first. Select the **Stop recording** icon to end collection.

## Read the results

Select a **Time range**. For numeric outputs, hover or tap a chart point, or focus the chart and use the arrow keys to inspect its timestamp, value, and unit. **Zoom to recorded period** fits the time axis around the collected readings. Dense charts keep each time bucket's first, last, lowest, and highest readings.

Open **Recorded values** to inspect raw readings, 25 per page. Use **Older** and **Newer** to move between pages, and **Back to latest** to return to the live page. Expand structured readings with **Show full value**. Published readings show milliseconds. PinPilot retains readings for seven days.

Use the **Refresh** icon to check for new readings now. **Delete readings** asks for confirmation before clearing the selected output's readings across all dates. If recording is active, new readings continue to be collected.

A workflow can also use **Record numeric output** to collect a numeric value during a published run. A **Sensor threshold** trigger evaluates live readings and can use a minimum duration and reset threshold. See [Automations](automations.md#choose-a-trigger).

## Recover missing readings

Check the selected output, time range, and device status. Select **Start recording** if recording is off. For sampled outputs, confirm the source is producing a value. The page checks for the first sample at least every five seconds while recording is active. For published outputs, wait for a fresh reading or trigger a publication. Text readings appear under **Recorded values**. If a configuration change renamed or removed the output, select an available output and start recording it.
