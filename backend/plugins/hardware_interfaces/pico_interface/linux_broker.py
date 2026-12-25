#!/usr/bin/python3 -I
"""Root helper accepting a fixed install request or a single account on stdin."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def validate(user, password):
    if not re.fullmatch(r"[a-zA-Z0-9_.][a-zA-Z0-9_.-]{0,63}", user or ""):
        raise ValueError("account")
    if not password or len(password.encode()) > 256 or any(c in password for c in "\r\n\0"):
        raise ValueError("password")


def replace(path, data, gid=None, mode=0o600):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
        tmp = Path(file.name)
        try:
            file.write(data)
            file.flush()
            if gid is not None:
                os.fchown(file.fileno(), 0, gid)
            file.close()
            os.chmod(tmp, mode)
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def merge_account(path, line, gid=None):
    account = line.split(b":", 1)[0] + b":"
    old = path.read_bytes().splitlines() if path.exists() else []
    rows = [row for row in old if not row.startswith(account)]
    replace(path, b"\n".join(rows + [line.strip()]) + b"\n", gid, 0o640 if gid is not None else 0o600)


def hash_account(binary, user, password):
    validate(user, password)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "passwd"
        # -c is confined to a fresh temporary file. The interactive format
        # preserves colons in passwords and keeps them out of process arguments.
        subprocess.run([binary, "-c", str(path), user], input=(password + "\n").encode() * 2,
                       check=True, timeout=10,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        line = path.read_bytes().strip()
        if not line.startswith(user.encode() + b":$"):
            raise ValueError("hash")
        return line


TOOLS = ("/usr/bin/mosquitto_passwd", "/usr/sbin/mosquitto", "/usr/bin/mosquitto_sub", "/usr/bin/ss")


def installed():
    return all(os.access(path, os.X_OK) for path in TOOLS)


def install_tools():
    if installed():
        return
    env = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "DEBIAN_FRONTEND": "noninteractive", "NEEDRESTART_MODE": "l"}
    for args in (["update"], ["install", "-y", "--no-remove", "mosquitto", "mosquitto-clients", "iproute2"]):
        subprocess.run(["/usr/bin/apt-get", *args], env=env, stdin=subprocess.DEVNULL,
                       stdout=sys.stderr, check=True)


def handle(request):
    import fcntl
    os.environ.clear()
    os.environ["PATH"] = "/usr/sbin:/usr/bin:/sbin:/bin"
    with open("/run/pinpilot-mosquitto.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if request == "install":
            install_tools()
            return
        if not isinstance(request, list) or len(request) != 2:
            raise ValueError("account")
        user, password = request
        import grp
        root = Path("/etc/mosquitto")
        passwd = root / "passwd"
        conf = root / "conf.d/pinpilot.conf"
        line = hash_account("/usr/bin/mosquitto_passwd", user, password)
        gid = grp.getgrnam("mosquitto").gr_gid
        previous = {p: p.read_bytes() if p.exists() else None for p in (passwd, conf)}
        restart = ["/usr/bin/systemctl", "restart", "mosquitto"]
        try:
            merge_account(passwd, line, gid)
            replace(conf, b"listener 1883\nallow_anonymous false\npassword_file /etc/mosquitto/passwd\n", gid, 0o640)
            subprocess.run(restart, check=True, timeout=25)
            output = subprocess.check_output(["ss", "-Hln4t", "sport", "=", ":1883"], timeout=5)
            if not re.search(rb"\s(?:0\.0\.0\.0|\*):1883\s", output):
                raise RuntimeError("listener")
        except Exception:
            for path, data in previous.items():
                if data is None:
                    path.unlink(missing_ok=True)
                else:
                    replace(path, data, gid, 0o640)
            subprocess.run(restart, timeout=25)
            raise


if __name__ == "__main__":
    try:
        handle(json.loads(sys.stdin.buffer.read(4096)))
        print("OK")
    except Exception:
        sys.exit("Mosquitto setup failed. Check prerequisites, conflicting listeners and journalctl.")
