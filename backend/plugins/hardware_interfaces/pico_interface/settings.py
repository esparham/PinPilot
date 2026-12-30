"""Files installed through MicroPython's USB connection."""

from pathlib import Path

DOWNLOADS = Path(__file__).with_name("downloads")
MAIN = DOWNLOADS / "main.py"
LAUNCHER = DOWNLOADS / "launcher.py"
OTA = DOWNLOADS / "pinpilot_ota.py"


def firmware_settings(options):
    transport = options["transport"]
    settings = {"BOARD_ID": options["board_id"], "TRANSPORT": "usb" if transport == "serial" else transport}
    if options.get("allow_python") is True:
        settings["ALLOW_PYTHON"] = True
    if transport == "mqtt":
        settings.update(WIFI_SSID=options.get("wifi_ssid", ""), WIFI_PASSWORD=options.get("wifi_password", ""),
                        MQTT_HOST=options["broker"], MQTT_PORT=options["port"],
                        MQTT_USERNAME=options.get("username", "").encode(),
                        MQTT_PASSWORD=options.get("password", "").encode())
        if options.get("update_key"):
            settings["UPDATE_KEY"] = options["update_key"]
    return "".join(f"{key} = {value!r}\n" for key, value in settings.items())


def firmware_files(options):
    if options["transport"] == "mqtt":
        return {"pinpilot_app.py": MAIN, "pinpilot_ota.py": OTA, "main.py": LAUNCHER}
    return {"main.py": MAIN}


def usb_install_args(options, settings):
    files = {"settings.py": settings, **firmware_files(options)}
    args = []
    for name, source in files.items():
        args.extend(("fs", "cp", str(source), ":/.stage-" + name, "+"))
    install = "import os\n"
    if options["transport"] == "mqtt":
        install += (
            "for name in ('.pinpilot-next', '.pinpilot-upload', 'pinpilot_trial.py'):\n"
            " if name in os.listdir('/'): os.remove('/' + name)\n"
        )
    install += "\n".join(f"os.rename('/.stage-{name}', '/{name}')" for name in files)
    return [*args, "exec", install]
