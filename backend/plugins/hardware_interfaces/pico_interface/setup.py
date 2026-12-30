"""USB provisioning. Only fixed event names may leave this module."""
from glob import glob
import ipaddress
import os
from pathlib import Path
import platform
import re
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time

from serial.tools import list_ports

from . import broker
from .settings import firmware_files, firmware_settings, usb_install_args
from .linux_broker import replace, validate

PLUGIN = Path(__file__).resolve().parent
ROOT = PLUGIN.parents[3]
LOCK = threading.Lock()
PROBE = """import sys
if sys.implementation.name == 'micropython':
 print('PP_MICRO')
 import network
 if hasattr(network,'WLAN'): print('PP_WLAN')
"""
VERIFY = """import network,time,machine,ubinascii
from settings import *
from umqtt.simple import MQTTClient, MQTTException
w=network.WLAN(network.STA_IF)
w.active(True)
w.disconnect()
w.connect(WIFI_SSID,WIFI_PASSWORD)
for i in range(80):
 if w.isconnected(): break
 time.sleep_ms(250)
connected=w.isconnected()
print('PP_WIFI',3 if connected else w.status())
if connected:
 c=MQTTClient(b'check-'+ubinascii.hexlify(machine.unique_id()),MQTT_HOST,port=MQTT_PORT,user=MQTT_USERNAME,password=MQTT_PASSWORD)
 c.set_callback(lambda t,m:None)
 try:
  c.connect()
 except MQTTException as exc:
  if exc.args and exc.args[0] in (4,5): print('PP_MQTT_AUTH')
  raise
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
    info = dict(broker.detect(), ports=ports(), host=lan(), bootsel=bootsel())
    if (info["os"] == "Linux" and not info.get("helper") and not info.get("canInstall")
            and (ROOT / "deploy/install-pico-broker.sh").is_file()):
        info["helperInstallCommand"] = f'cd {shlex.quote(str(ROOT))} &&\nsudo sh deploy/install-pico-broker.sh "$(id -gn)"'
    return info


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


def validate_options(options):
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


def verify_network(mp, emit):
    emit("networkProbe")
    try:
        result = mp("exec", VERIFY, check=False)
    except subprocess.TimeoutExpired:
        raise Failure("mqtt") from None
    lines = result.splitlines()
    if b"PP_WIFI 3" not in lines:
        raise Failure("ssid" if b"PP_WIFI -2" in lines else "wifiAuth" if b"PP_WIFI -3" in lines else "wifi")
    emit("connected")
    if b"PP_MQTT_AUTH" in result:
        raise Failure("mqttAuth")
    if b"PP_CONNACK" not in result:
        raise Failure("mqtt")
    emit("connack")
    if b"PP_SUBACK" not in result:
        raise Failure("subscribe")
    emit("suback")


def provision(options, emit, *, diagnostics=False, manage=False, env=False, probe_network=True):
    validate_options(options)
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
                if b"PP_LIB" not in mp("exec", "from umqtt.simple import MQTTClient;print('PP_LIB')", check=False):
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
                mp(*usb_install_args(options, settings))
            emit("verify")
            readback = Path(folder) / "readback"
            try:
                mp("fs", "cp", ":/settings.py", str(readback))
                if readback.read_bytes() != expected:
                    raise Failure("drift")
                for name, source in firmware_files(options).items():
                    mp("fs", "cp", ":/" + name, str(readback))
                    if readback.read_bytes() != source.read_bytes():
                        raise Failure("drift")
            except Failure:
                raise Failure("drift") from None
            emit("matched")
            if b"PP_LIB" not in mp("exec", "from umqtt.simple import MQTTClient;print('PP_LIB')", check=False):
                raise Failure("library")
            if probe_network:
                verify_network(mp, emit)
                report_environment(options, emit, update=env and not diagnostics)
        finally:
            mp("reset")


def report_environment(options, emit, *, update):
    if update:
        emit("environment")
        sync_env(ROOT / ".env", options)
        emit("restart")
    elif any(os.getenv("PINPILOT_MQTT_" + key.upper()) != options[key] for key in ("username", "password")):
        emit("envDrift")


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
