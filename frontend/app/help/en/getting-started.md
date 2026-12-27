# Getting started

Install PinPilot, sign in, and make a simulated button toggle an LED. The tutorial uses mock GPIO and needs no connected devices.

## Install PinPilot

On Debian 13 or Raspberry Pi OS Trixie, run `dpkg --print-architecture`. Choose the matching `arm64` or `armhf` package from [PinPilot releases](https://github.com/esparham/PinPilot/releases). From the folder containing the package, run the following, substituting the downloaded filename.

```sh
sudo apt install ./pinpilot_0.2.0_arm64.deb
systemctl status pinpilot
```

APT starts the service. Open `http://<pi-address>:8000` from your local network. If the service fails to start, see [Diagnostics](diagnostics.md#when-the-ui-is-unavailable). For a source installation on Debian, Ubuntu, or Fedora, run `sudo bash deploy/install.sh` from the checkout. See the [installation reference](https://github.com/esparham/PinPilot/blob/main/docs/INSTALL.md) for prerequisites, upgrades, and service configuration.

## Start a mock workspace

If you're developing from a checkout, install the dependencies from the repository root with Python 3.10+ and Node.js 22.22+.

```sh
python3 -m venv .venv
.venv/bin/python backend/install_requirements.py
npm --prefix frontend ci
```

With Mosquitto installed or a broker configured, run `./dev-backend.sh` in one terminal and `./dev-frontend.sh` in another. Open `http://localhost:3000`. The backend launcher uses mock GPIO by default. In a fresh workspace, use the following in place of the backend launcher to run without MQTT. In an existing workspace, you can disable it in [Settings → Workflow MQTT](settings.md#workflow-mqtt).

```sh
env -u PINPILOT_MQTT_HOST PINPILOT_GPIO_MODE=mock .venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

On an installed service, set `PINPILOT_GPIO_MODE=mock` in the service environment and restart it before the tutorial. Use a disposable workspace for experiments so existing automations and devices are out of the way. Check that the sidebar reports **Mock mode** under **GPIO runtime**.

## Create the administrator

In local development, open **First-time setup**, choose a username and a password of at least 12 characters, and create the account. Service installations use terminal setup by default.

```sh
sudo pinpilot admin init
```

Sign in with the username and password you created. If you forget the password, use the instructions under **Forgot your password?** on the login screen, or see [account recovery](settings.md#account).

![First-time setup with fields for username, password, and password confirmation](../../../public/help-images/setup.png)

*Browser setup in a disposable development workspace.*

## Add a button and an LED

1. Open **Hardware** and select free **BCM 17** on the pin map. Choose **Push button**, select **GPIO 17** in the dialog if it is cleared, name it `Demo button`, and select **Add component**.
2. Select free **BCM 27**, choose **LED**, reselect **GPIO 27** if needed, name it `Demo LED`, and add it. On a 40-pin Raspberry Pi header these are physical pins 11 and 13 respectively. If either is occupied, pick another free GPIO.
3. Scroll to the configured devices. In mock mode the button has a **Test** control. Hold it briefly to simulate a press, then release it. You can also switch the LED on or off directly to verify its controls.

## Build and run the automation

1. Open **Automations → Workflows** and select **New workflow**. Name the workflow `Button-controlled light`. Open the trigger card, select **Demo button**, and choose **Pressed**. Select **Add trigger**, then **Continue without sample**.
2. Select **+** after the trigger, then choose **Toggle** for **Demo LED** and open its step settings.
3. Choose **Run to here** to test the action and inspect **Output**. If the editor asks for a trigger sample, use the trigger's sample controls or enter `{}` as sample JSON. The toggle needs no trigger fields.
4. Select **Done**, then **Publish & start**. Open **Hardware**, then use **Test** on **Demo button**. The LED should change state on each press.
5. Return to the workflow, open **Run history**, and select the latest run. Confirm that the trigger and toggle step completed. If the LED only responds during tests, check that you published the draft and the workflow is running.

![Automation canvas connecting the Demo button's Pressed event to the Demo LED's Toggle action](../../../public/help-images/automations.png)

*The button light workflow with mock devices.*

Continue with [Automations](automations.md) to try a manual trigger, or [Output history](history.md) to record a device value over time.
