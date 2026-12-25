"""USB provisioning. Only fixed event names may leave this module."""
from glob import glob
import ipaddress
import os
from pathlib import Path
import platform
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time

from serial.tools import list_ports

from . import broker, firmware_settings
from .linux_broker import replace, validate

PLUGIN = Path(__file__).resolve().parent
ROOT = PLUGIN.parents[3]
MAIN = PLUGIN / "downloads/main.py"
LOCK = threading.Lock()
PROBE = """import sys
if sys.implementation.name == 'micropython':
 print('PP_MICRO')
 import network
 if hasattr(network,'WLAN'): print('PP_WLAN')
"""
VERIFY = """import network,time,machine,ubinascii
from settings import *
from umqtt.simple import MQTTClient
w=network.WLAN(network.STA_IF)
w.active(True)
w.disconnect()
w.connect(WIFI_SSID,WIFI_PASSWORD)
for i in range(80):
 if w.status()<0 or w.isconnected(): break
 time.sleep_ms(250)
print('PP_WIFI',w.status())
if w.status()==3:
 c=MQTTClient(b'check-'+ubinascii.hexlify(machine.unique_id()),MQTT_HOST,port=MQTT_PORT,user=MQTT_USERNAME,password=MQTT_PASSWORD)
 c.set_callback(lambda t,m:None)
 c.connect()
 print('PP_CONNACK')
 c.subscribe(('pinpilot/pico/'+BOARD_ID+'/request').encode())
 c.disconnect()
 print('PP_SUBACK')
"""


class Failure(Exception):
    pass


def ports():
    system = platform.system()
    devices = []
    aliases = sorted(glob("/dev/serial/by-id/*")) if system == "Linux" else []
    for port in list_ports.comports():
        match = (port.vid, port.pid) == (0x2E8A, 5)
        if not match and not (port.vid is None and "micropython" in str(port.description).lower()):
            continue
        if system == "Windows":
            if re.fullmatch(r"COM[1-9]\d*", port.device, re.I):
                devices.append(port.device.upper())
            continue
        path = os.path.realpath(port.device)
        if system == "Darwin" and port.device.startswith("/dev/tty.usbmodem"):
            path = os.path.realpath(port.device.replace("/tty.", "/cu."))
        if path.startswith(("/dev/cu.usbmodem", "/dev/ttyACM")):
            devices.append(next((a for a in aliases if os.path.realpath(a) == path), path))
    return sorted(set(devices), key=lambda p: ("/by-id/" not in p, p))


def bootsel():
    if platform.system() == "Windows":
        import ctypes
        for drive in "DEFGHIJKLMNOPQRSTUVWXYZ":
            label = ctypes.create_unicode_buffer(256)
            if ctypes.windll.kernel32.GetVolumeInformationW(drive + ":\\", label, 256, None, None, None, None, 0):
                if label.value in ("RPI-RP2", "RP2350"):
                    return True
    return any(glob(root + name) for root in ("/Volumes/", "/media/*/", "/run/media/*/", "/media/")
               for name in ("RPI-RP2", "RP2350"))


def select_port(path):
    available = ports()
    if not path:
        if len(available) != 1:
            raise Failure("uf2" if bootsel() else "selectPort")
        path = available[0]
    if platform.system() == "Windows":
        if not re.fullmatch(r"COM[1-9]\d*", path, re.I):
            raise Failure("absolute")
        path = path.upper()
    else:
        if not os.path.isabs(path):
            raise Failure("absolute")
        path = os.path.realpath(path)
        available = list(map(os.path.realpath, available))
    if path not in available:
        raise Failure("selectPort")
    return path


def valid_host(host):
    try:
        ip = ipaddress.IPv4Address(host)
        return not (ip.is_loopback or ip.is_unspecified or ip.is_multicast or ip.is_link_local or ip.is_reserved)
    except ValueError:
        return False


def lan():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("192.0.2.1", 80))
            address = sock.getsockname()[0]
            if valid_host(address):
                return address
    except OSError:
        pass
    try:
        return next((ip for ip in socket.gethostbyname_ex(socket.gethostname())[2] if valid_host(ip)), "")
    except OSError:
        return ""


def scan():
    return dict(broker.detect(), ports=ports(), host=lan(), bootsel=bootsel())


def sync_env(path, options):
    values = {"PINPILOT_MQTT_USERNAME": options["username"], "PINPILOT_MQTT_PASSWORD": options["password"]}
    old = path.read_bytes() if path.exists() else b""
    lines = old.decode().splitlines()
    for key, value in values.items():
        lines = [line for line in lines if not re.match(rf"^\s*(?:export\s+)?{key}\s*=", line)]
        lines.append(key + "='" + value.replace("'", "'\\''") + "'")
    data = ("\n".join(lines) + "\n").encode()
    if old != data:
        if old:
            replace(path.with_name(path.name + ".bak"), old)
        replace(path, data)


def check_monitor(path):
    if platform.system() == "Windows":
        return  # Windows serial opens are exclusive.
    command = ["lsof", "-t", path] if shutil.which("lsof") else ["fuser", path]
    if shutil.which(command[0]):
        try:
            if subprocess.run(command, capture_output=True, timeout=4).stdout.strip():
                raise Failure("usb")
        except (OSError, subprocess.SubprocessError):
            pass


def journal(emit):
    if platform.system() != "Linux":
        return
    try:
        log = broker.run("journalctl", "--no-pager", "-q", "-u", "mosquitto", "-n", "30", timeout=5)
    except (OSError, subprocess.SubprocessError):
        log = b""
    if not log:
        emit("logUnavailable")
    else:
        emit("logAuth" if b"not authorised" in log.lower() or b"not authorized" in log.lower() else "logOk")


def subscription(options, emit):
    """Report only the client acknowledgement, never broker payloads or debug text."""
    if platform.system() == "Windows" or not shutil.which("mosquitto_sub"):
        return  # The board also checks SUBACK on every platform.
    with tempfile.TemporaryDirectory() as folder:
        config = Path(folder) / "mosquitto_sub"
        config.write_text("-u " + options["username"] + "\n-P " + options["password"] + "\n", encoding="utf8")
        try:
            result = subprocess.run(
                ["mosquitto_sub", "-h", options["broker"], "-p", "1883", "-t",
                 "pinpilot/pico/" + options["board_id"] + "/reply", "-d", "-C", "1", "-W", "2"],
                env={**os.environ, "XDG_CONFIG_HOME": folder}, timeout=6, capture_output=True)
            ack = b"received SUBACK" in (result.stdout + result.stderr)
        except (OSError, subprocess.SubprocessError):
            ack = False
        emit("hostSub" if ack else "hostCheck")


def provision(options, emit, *, diagnostics=False, manage=False, env=False):
    if options.get("transport") != "mqtt" or options.get("tls") or options.get("port") != 1883:
        raise Failure("transport")
    if not valid_host(options.get("broker")):
        raise Failure("lan")
    try:
        validate(options.get("username"), options.get("password"))
        if not options.get("wifi_ssid") or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", options.get("board_id", "")):
            raise ValueError()
    except ValueError:
        raise Failure("credentials") from None
    path = select_port(options.get("firmware_usb_path"))
    if manage and not diagnostics and platform.system() == "Linux" and not Path(broker.HELPER).is_socket():
        raise Failure("helper")
    if diagnostics:
        journal(emit)
        subscription(options, emit)
    check_monitor(path)
    with tempfile.TemporaryDirectory() as folder:
        def mp(*args, timeout=40, check=True):
            result = subprocess.run([sys.executable, "-m", "mpremote", "connect", path, *args],
                                    capture_output=True, timeout=timeout, env={**os.environ, "XDG_CONFIG_HOME": folder})
            if result.returncode and check:
                raise Failure("usb")
            return result.stdout

        probe = mp("exec", PROBE, check=False)
        if b"PP_MICRO" not in probe:
            raise Failure("usb")
        try:
            if b"PP_WLAN" not in probe:
                raise Failure("uf2")
            settings = Path(folder) / "settings.py"
            expected = firmware_settings(options).encode()
            if not diagnostics:
                emit("install")
                for _ in range(2):
                    try:
                        mp("mip", "install", "umqtt.simple", timeout=45)
                        mp("exec", "from umqtt.simple import MQTTClient")
                        break
                    except (Failure, subprocess.TimeoutExpired):
                        continue
                else:
                    emit("offline")
                    mp("exec", "import os\nif 'lib' not in os.listdir('/'): os.mkdir('/lib')"
                       "\nif 'umqtt' not in os.listdir('/lib'): os.mkdir('/lib/umqtt')")
                    mp("fs", "cp", str(Path(__file__).parent / "vendor/simple.py"), ":/lib/umqtt/simple.py")
                    mp("exec", "from umqtt.simple import MQTTClient")
                mp("reset")
                time.sleep(1)  # Allow USB to disconnect before checking for re-enumeration.
                emit("broker")
                if manage:
                    adapter = broker.detect()["adapter"]
                    broker.configure(adapter, options["username"], options["password"], options["broker"])
                else:
                    emit("external")
                emit("sync")
                for _ in range(20):
                    time.sleep(.5)
                    try:
                        path = select_port(options.get("firmware_usb_path") or path)
                    except Failure:
                        continue
                    break
                else:
                    raise Failure("selectPort")
                settings.write_bytes(expected)
                mp("fs", "cp", str(settings), ":/.pinpilot-settings.py", "+",
                   "fs", "cp", str(MAIN), ":/.pinpilot-main.py", "+",
                   "exec", "import os; os.rename('/.pinpilot-settings.py','/settings.py'); os.rename('/.pinpilot-main.py','/main.py')")
            emit("verify")
            readback = Path(folder) / "readback"
            try:
                mp("fs", "cp", ":/settings.py", str(readback))
                if readback.read_bytes() != expected:
                    raise Failure("drift")
                mp("fs", "cp", ":/main.py", str(readback))
            except Failure:
                raise Failure("drift") from None
            if readback.read_bytes() != MAIN.read_bytes():
                raise Failure("drift")
            emit("matched")
            if b"PP_LIB" not in mp("exec", "from umqtt.simple import MQTTClient;print('PP_LIB')", check=False):
                raise Failure("library")
            try:
                result = mp("exec", VERIFY, check=False)
            except subprocess.TimeoutExpired:
                raise Failure("mqtt") from None
            if b"PP_WIFI 3" not in result:
                raise Failure("ssid" if b"PP_WIFI -2" in result else "wifiAuth" if b"PP_WIFI -3" in result else "wifi")
            emit("connected")
            if b"PP_CONNACK" not in result:
                raise Failure("mqtt")
            emit("connack")
            if b"PP_SUBACK" not in result:
                raise Failure("subscribe")
            emit("suback")
            if env and not diagnostics:
                emit("environment")
                sync_env(ROOT / ".env", options)
                emit("restart")
            elif any(os.getenv("PINPILOT_MQTT_" + key.upper()) != options[key] for key in ("username", "password")):
                emit("envDrift")
        finally:
            mp("reset")


def setup_pico_mqtt(options, emit, **flags):
    if not LOCK.acquire(False):
        emit("error:busy")
        return False
    stage = "preflight"

    def report(event):
        nonlocal stage
        stage = event
        emit(event)

    try:
        report(stage)
        provision(options, report, **flags)
        emit("done")
        return True
    except Failure as exc:
        emit("error:" + str(exc))
    except Exception:
        emit("error:" + (stage if stage in ("broker", "environment") else "usb"))
    finally:
        LOCK.release()
    return False
