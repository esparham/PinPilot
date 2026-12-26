# Output history

Use **Output history** to record and inspect values published by hardware or a data source. Use an automation's run history to inspect a particular workflow execution.

![Output history showing recorded readings and the selected device output](../../../public/help-images/history.png)

*An active recording with recent demo readings.*

## Start and stop recording

1. Add a device or a [data source](sources.md) with an output. A clock, sensor, or HTTP response field works.
2. Open **Output history**. Choose the device and output from **Hardware and data sources**.
3. For a sampled output, enter a **Recording interval (seconds)** from 1 to 3,600. The default is 60 seconds. Start recording and wait for an interval to pass.
4. For a published output, start recording, then trigger a new reading or wait for the next one. For example, send a request from an HTTP source and wait for it to complete. Published outputs record each new reading, including repeated values when the plugin reports them.
5. Select a recording under **Running recordings** to jump to that output. Use **Stop recording** to end collection.

## Read the results

Select a time range that includes your test. Numeric values appear in the chart. Recent values let you inspect individual samples and expand structured values. Use **Fit recorded values** when the current scale makes changes hard to see. Samples are retained for seven days.

A workflow can also use its **Record reading** action for a numeric output. A **Sensor threshold** trigger evaluates live readings and can use a minimum duration and reset threshold. See [Automations](automations.md#choose-a-trigger).

## Recover missing readings

Check that the right port is selected and the device is online. If the page asks you to start recording, select **Start recording** for that output. For sampled outputs, confirm the source is publishing a value. The page checks for the first sample at least every five seconds while recording is active. For published outputs, trigger a fresh reading if the page is waiting for one. Text readings appear under **Recent values**. If a configuration change renamed or removed the output, select an available port and start a recording for that port.
