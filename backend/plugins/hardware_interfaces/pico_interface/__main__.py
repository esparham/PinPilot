"""Run python -m pico_interface from backend/plugins/hardware_interfaces."""
import argparse
from getpass import getpass, GetPassWarning
import json
import warnings
import os

from .setup import ROOT, scan, setup_pico_mqtt


def main():
    parser = argparse.ArgumentParser(description="Provision a Pico W or Pico 2 W over USB")
    parser.add_argument("--scan", action="store_true")
    parser.add_argument("--port", help="absolute USB path or COM number")
    parser.add_argument("--host", help="broker LAN IPv4")
    parser.add_argument("--board", default="bedroom")
    parser.add_argument("--ssid")
    parser.add_argument("--username", default=os.getenv("PINPILOT_MQTT_USERNAME"))
    parser.add_argument("--external", action="store_true", help="leave broker unchanged")
    parser.add_argument("--sync-env", action="store_true", help="back up and update repository .env")
    parser.add_argument("--diagnostics", action="store_true", help="check saved files and connectivity only")
    args = parser.parse_args()
    warnings.simplefilter("error", GetPassWarning)
    try:
        info = scan()
    except Exception:
        parser.error("Discovery failed. Check USB permissions and broker tools.")
    print(info)
    if args.scan:
        return
    if info["bootsel"]:
        print("BOOTSEL detected. Install the matching Pico W or Pico 2 W MicroPython UF2.")
    if info.get("firewall") is False:
        print("Check Windows Firewall inbound TCP 1883 for the private LAN.")
    options = dict(transport="mqtt", board_id=args.board, firmware_usb_path=args.port,
                   broker=args.host or info["host"], port=1883, wifi_ssid=args.ssid or input("2.4 GHz SSID: "),
                   wifi_password=getpass("Wi-Fi password: "), username=args.username or input("MQTT username: "),
                   password=os.getenv("PINPILOT_MQTT_PASSWORD") or getpass("MQTT password: "))
    # Share recovery guidance with the wizard when running from a source checkout.
    locale = ROOT / "frontend/i18n/locales/en.json"
    messages = json.loads(locale.read_text(encoding="utf8"))["picoWizard"] if locale.is_file() else {}

    def progress(event):
        category = "errors" if event.startswith("error:") else "events"
        message = messages.get(category, {}).get(event.removeprefix("error:"), "")
        if event == "done":
            message = "USB verification complete. The Pico rebooted."
        print(event, message, flush=True)

    if not setup_pico_mqtt(options, progress, diagnostics=args.diagnostics, manage=not args.external, env=args.sync_env):
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        main()
    except (GetPassWarning, EOFError):
        raise SystemExit("Run setup from an interactive terminal with password echo disabled.") from None
