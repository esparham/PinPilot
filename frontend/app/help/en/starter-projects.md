# Starter projects

Starter projects create automation drafts from devices you assign. Review the wiring, test the drafts, and publish each workflow you want to run.

![Starter Projects showing the Button light project, its wiring notes, and device assignments](../../../public/help-images/starter-projects.png)

*Button light with a mock button and LED assigned.*

## Button light

Add a button and LED under [Hardware](hardware.md). Open **Starter projects**, choose **Button-controlled light**, and assign both devices. Select **Create workflow draft**. The editor opens a draft that toggles the LED on **Pressed**. Test the action, select **Publish & start**, and press the button. In mock mode use **Test** from the button's Hardware card. Check that the LED toggles and a published run appears in **Run history**.

## Motion light

Add a motion sensor and an LED. Choose **Motion-triggered night light**, assign them, and create the drafts. PinPilot creates two workflows. One turns the light on when motion is detected and the other turns it off when motion clears. Open and publish both from **Automations**.

On a Pi, use the wiring guidance and allow the sensor to stabilize according to its documentation. In mock mode use **Simulate motion** and then **Clear simulated motion**. Verify that each event runs the corresponding workflow.

## Temperature logger

Add a DHT22 under **Hardware**. Choose **Temperature logger**, select the sensor, and create the draft. It records `temperature_c` on a five-minute schedule. Test it if a temperature reading is available, then publish. After the schedule runs, choose the sensor's temperature output in [Output history](history.md) to see the samples. In mock GPIO, the driver supplies sample readings.

## Fix a missing device

If a dropdown is empty, follow **Add a device** or create the required type from **Hardware**. Review the available GPIO list and verify the device is available. If a new draft exists but no runs appear, confirm you published it and look for the expected trigger event or the next scheduled time.
