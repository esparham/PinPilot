"""Portable Pico setup, independent of the Linux GPIO runtime."""

PICO_KINDS = {"pico_interface", "pico_wired_interface"}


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
    return "".join(f"{key} = {value!r}\n" for key, value in settings.items())
