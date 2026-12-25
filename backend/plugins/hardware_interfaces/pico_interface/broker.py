"""Broker adapters. Command output is private, including on failure."""
import json
import os
from pathlib import Path
import platform
import re
import shutil
import socket
import subprocess
import time

from .linux_broker import hash_account, installed, merge_account, replace

HELPER = "/run/pinpilot-mosquitto.sock"
IMAGE = "eclipse-mosquitto:2"
NAME = "pinpilot-mosquitto"


def run(*args, data=None, timeout=30):
    return subprocess.run(args, input=data, capture_output=True, check=True, timeout=timeout).stdout


def brew_paths():
    prefix = Path(run("brew", "--prefix").decode().strip())
    for directory in (prefix / "etc/mosquitto", prefix / "opt/mosquitto/etc/mosquitto"):
        if (directory / "mosquitto.conf").is_file():
            return directory, prefix / "bin/mosquitto_passwd"
    return None


def detect():
    system = platform.system()
    result = {"os": system, "adapter": "external"}
    if system == "Linux":
        available = Path(HELPER).is_socket() and os.access(HELPER, os.W_OK)
        result["helper"] = available and installed()
        result["canInstall"] = available and not result["helper"]
        result["adapter"] = "systemd"
    elif system == "Darwin" and shutil.which("brew") and brew_paths():
        result["adapter"] = "brew"
    else:
        result["adapter"] = shutil.which("docker") and "docker" or (
            "podman" if shutil.which("podman") else "external")
    if system == "Windows":
        root = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "mosquitto"
        binary = shutil.which("mosquitto.exe") or root / "mosquitto.exe"
        if Path(binary).exists():
            result["native"] = str(Path(binary).with_name("mosquitto.conf"))
        try:
            result["firewall"] = bool(run("powershell.exe", "-NoProfile", "-Command",
                "Get-NetFirewallRule -Enabled True -Direction Inbound -Action Allow | "
                "Get-NetFirewallPortFilter | Where-Object { $_.Protocol -eq 'TCP' -and "
                "$_.LocalPort -eq '1883' } | Select-Object -First 1", timeout=10).strip())
        except (OSError, subprocess.SubprocessError):
            result["firewall"] = False
    return result


def homebrew(user, password):
    directory, binary = brew_paths()
    conf = directory / "mosquitto.conf"
    passwd = directory / "pinpilot.passwd"
    old = conf.read_bytes()
    base = re.sub(rb"(?ms)^# PinPilot begin\n.*?^# PinPilot end\n?", b"", old)
    if re.search(rb"(?m)^\s*(listener|password_file|allow_anonymous)\s", base):
        raise ValueError("existing listener")
    merge_account(passwd, hash_account(binary, user, password))
    block = f"# PinPilot begin\nlistener 1883 0.0.0.0\nallow_anonymous false\npassword_file {passwd}\n# PinPilot end\n"
    replace(conf, base.rstrip() + b"\n" + block.encode())
    try:
        run("brew", "services", "restart", "mosquitto")
    except Exception:
        replace(conf, old)
        raise


# Only the new account is hashed. Never run -U on the existing password file.
INIT = """
set -eu
umask 077
cd /mosquitto/config
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
IFS= read -r user
mosquitto_passwd -c "$tmp" "$user"
touch passwd
awk -F: 'NR==1 {u=$1} NR>1 && ("x"$1)!=("x"u) {print}' "$tmp" passwd > passwd.new
cat "$tmp" >> passwd.new
mv passwd.new passwd
printf '%s\\n' 'listener 1883 0.0.0.0' 'allow_anonymous false' 'password_file /mosquitto/config/passwd' > mosquitto.conf
chown 1883:1883 passwd mosquitto.conf
chmod 600 passwd mosquitto.conf
"""


def container(engine, user, password):
    volume = NAME + ":/mosquitto/config"
    run(engine, "run", "--rm", "-i", "-v", volume, "--entrypoint", "sh", IMAGE,
        "-c", INIT, data=f"{user}\n{password}\n{password}\n".encode(), timeout=180)
    existing = run(engine, "ps", "-a", "--filter", "label=pinpilot.broker=true", "--format", "{{.Names}}")
    if NAME.encode() in existing.splitlines():
        run(engine, "restart", NAME)
    else:
        run(engine, "run", "-d", "--name", NAME, "--label", "pinpilot.broker=true",
            "--restart", "unless-stopped", "-p", "1883:1883", "-v", volume, IMAGE)


def linux_request(request):
    with socket.socket(socket.AF_UNIX) as channel:
        channel.settimeout(900 if request == "install" else 85)
        channel.connect(HELPER)
        channel.sendall(json.dumps(request).encode())
        channel.shutdown(socket.SHUT_WR)
        with channel.makefile("rb") as response:
            if response.readline(16) != b"OK\n":
                raise RuntimeError("helper")


def configure(adapter, user, password, host):
    if adapter == "systemd":
        linux_request([user, password])
    elif adapter == "brew":
        homebrew(user, password)
    elif adapter in ("docker", "podman"):
        container(adapter, user, password)
    else:
        raise ValueError("adapter")
    for _ in range(20):
        try:
            with socket.create_connection((host, 1883), timeout=1):
                return
        except OSError:
            time.sleep(.5)
    raise RuntimeError("listener")
