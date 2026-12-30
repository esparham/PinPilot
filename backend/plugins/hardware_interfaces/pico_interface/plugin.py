import errno
import fcntl
import json
import os
import queue
import re
import select
import struct
import subprocess
import sys
import tempfile
import termios
import time
from contextlib import suppress
from pathlib import Path
from uuid import uuid4

from .settings import firmware_settings, usb_install_args
from . import extensions, firmware, wireless_update
import paho.mqtt.client as mqtt

from backend.plugins.runtime.hardware_protocols import CAPABILITIES as EXTENDED_CAPABILITIES, mock_transaction, transaction


def resolve(kind, options):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", options["board_id"]):
        raise ValueError("Board ID must contain only letters, digits, underscores, or hyphens")
    transport = options["transport"]
    disabled_endpoints = []
    if transport in {"serial", "uart"}:
        claim = {"type": "os", "path": options["serial_path"]}
        if transport == "uart":
            claim["pins"] = [15, 14]
            disabled_endpoints = ["GP0", "GP1"]
    else:
        claim = {"type": "mqtt", "broker": options["broker"], "port": options["port"],
                 "topic": f"pinpilot/pico/{options['board_id']}"}
    analog_pins = options.get("monitor_analog", [])
    gpio_pin = options.get("monitor_gpio", "none")
    monitors = [*analog_pins, *([gpio_pin] if gpio_pin != "none" else [])]
    if len(set(monitors)) != len(monitors) or set(monitors).intersection(disabled_endpoints):
        raise ValueError("Monitor pins must be distinct and available")
    disabled_endpoints.extend(monitors)
    resources = [claim]
    if transport != "serial" and (path := options.get("firmware_usb_path")):
        resources.append({"type": "os", "path": path})
    outputs = [{"name": pin, "label": pin, "type": "number", "unit": "ratio",
                "min": 0, "max": 1, "required": True} for pin in analog_pins]
    return {"resources": resources, "disabled_endpoints": disabled_endpoints, "outputs": outputs}


class Pico:
    def __init__(self, options, context):
        self.options = options
        self.context = context
        self.pin_states = {}
        self.mock_extensions = {}
        self.analog_above = {}
        self.edge_sessions = {}
        self.monitor_request = {"pull": "up", "debounce_us": 0, "subscription": uuid4().hex}
        self.last_connection_check = -float("inf")
        self.connection_status = None
        self.registers = {}
        self.paused = False
        self.fd = None
        self.client = None
        self.responses = queue.Queue(maxsize=32)
        self.ready = queue.Queue(maxsize=1)
        self.buffer = b""
        self.topic = f"pinpilot/pico/{options['board_id']}"

    def serial(self, request):
        if self.fd is None:
            self.fd = os.open(self.options["serial_path"], os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
            attrs = termios.tcgetattr(self.fd)
            attrs[:4] = [0, 0, termios.CS8 | termios.CREAD | termios.CLOCAL | termios.HUPCL, 0]
            attrs[4:6] = [termios.B115200, termios.B115200]
            attrs[6][termios.VMIN] = 1
            attrs[6][termios.VTIME] = 0
            # Draining the TTY here can block before the request timeouts start.
            termios.tcsetattr(self.fd, termios.TCSANOW, attrs)
            if self.options["transport"] == "serial":
                # USB CDC uses DTR to decide whether the host is ready to receive.
                try:
                    fcntl.ioctl(self.fd, termios.TIOCMBIS, struct.pack("i", termios.TIOCM_DTR))
                except OSError as exc:
                    if exc.errno != errno.ENOTTY:
                        raise
        # Invalidate any frame left on the Pico by an interrupted write.
        packet = b"!\n" + json.dumps(request).encode() + b"\n"
        while packet:
            if not select.select([], [self.fd], [], 1)[1]:
                raise TimeoutError("Pico serial write timed out")
            packet = packet[os.write(self.fd, packet):]
        deadline = time.monotonic() + 2
        while remaining := max(0, deadline - time.monotonic()):
            if not select.select([self.fd], [], [], remaining)[0]:
                break
            block = os.read(self.fd, 4096)
            if not block:
                raise OSError("Pico serial port disconnected")
            self.buffer += block
            while b"\n" in self.buffer:
                line, self.buffer = self.buffer.split(b"\n", 1)
                try:
                    reply = json.loads(line)
                    if isinstance(reply, dict) and reply.get("id") == request["id"]:
                        return reply
                except ValueError:
                    pass
            if len(self.buffer) > 32768:
                self.buffer = b""
        raise TimeoutError("Pico did not answer over serial")

    def connect_mqtt(self):
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        if self.options.get("username"):
            client.username_pw_set(self.options["username"], self.options.get("password"))
        if self.options.get("tls"):
            client.tls_set()
        ready = self.ready

        def report_ready(error):
            with suppress(queue.Full):
                ready.put_nowait(error)

        def subscribe(client, userdata, flags, reason, properties):
            if reason.is_failure:
                report_ready(f"MQTT broker rejected the connection: {reason}")
            else:
                client.subscribe(self.topic + "/reply")

        def subscribed(client, userdata, mid, reasons, properties):
            if any(reason.is_failure for reason in reasons):
                report_ready("MQTT broker rejected the Pico reply topic subscription")
            else:
                report_ready(None)

        def receive(client, userdata, message):
            try:
                reply = json.loads(message.payload)
                if isinstance(reply, dict):
                    self.responses.put_nowait(reply)
            except (ValueError, queue.Full):
                pass

        client.on_connect = subscribe
        client.on_subscribe = subscribed
        client.on_message = receive
        self.client = client
        client.connect_timeout = 3
        client.connect(self.options["broker"], self.options["port"], keepalive=15)
        client.loop_start()
        if error := ready.get(timeout=3):
            self.close()
            self.publish_connection(error)
            raise ValueError(error)

    def network(self, request):
        if self.client is None:
            self.connect_mqtt()
        deadline = time.monotonic() + 2
        info = self.client.publish(self.topic + "/request", json.dumps(request), qos=0)
        if info.rc != mqtt.MQTT_ERR_SUCCESS:
            raise OSError("Pico MQTT broker is disconnected")
        while remaining := max(0, deadline - time.monotonic()):
            reply = self.responses.get(timeout=remaining)
            if reply.get("id") == request["id"]:
                return reply
        raise TimeoutError("Pico did not answer over MQTT")

    def publish_connection(self, error=None):
        status = {"available": error is None, "error": error}
        if status != self.connection_status:
            self.context.publish_status(status)
            self.connection_status = status

    def exchange(self, capability, values, extension_revision=None):
        try:
            result = self.transfer(capability, values, extension_revision)
        except (ValueError, RuntimeError, OSError):
            self.analog_above.clear()
            self.edge_sessions.clear()
            raise
        if capability == "analog_read":
            threshold = self.options.get("threshold", 0.5)
            for pin, value in result.items():
                self.edge_sessions.pop(pin, None)
                above = value >= threshold
                if pin in self.analog_above and above != self.analog_above[pin]:
                    self.context.emit("above_threshold" if above else "below_threshold", {"pin": pin, "value": value, "threshold": threshold})
                self.analog_above[pin] = above
        elif capability in {"digital_edges", "gpio_edges"}:
            edges = []
            for pin, state in result.items():
                self.analog_above.pop(pin, None)
                session = (capability, state.get("session"), values[pin])
                if self.edge_sessions.get(pin) == session and not state.get("overflow"):
                    for edge in state["edges"]:
                        if capability == "gpio_edges":
                            edges.append((edge[0], pin, bool(edge[2])))
                        else:
                            edges.append((len(edges), pin, not edge))
                self.edge_sessions[pin] = session
            for _, pin, level in sorted(edges):
                self.context.emit("rising_edge" if level else "falling_edge", {"pin": pin, "value": level})
        else:
            for pin in values:
                self.analog_above.pop(pin, None)
                self.edge_sessions.pop(pin, None)
        return result

    def transfer(self, capability, values, extension_revision=None):
        self.paused = False
        if capability in EXTENDED_CAPABILITIES:
            key, peer, _ = transaction(capability, values)
            if capability == "uart_transfer":
                tx, rx = int(key[2:]), int(peer[2:])
                uart_id = (tx // 4 + tx // 8) % 2
                if tx % 4 != 0 or rx % 4 != 1 or (rx // 4 + rx // 8) % 2 != uart_id:
                    raise ValueError("Invalid hardware UART TX/RX pins")
                if self.options.get("transport") == "uart" and uart_id == 0:
                    raise ValueError("UART0 is reserved for PinPilot transport")
        if self.context.mock:
            if extension_revision and capability != "addressable_led_write":
                for spec in self.mock_extensions.values():
                    if spec["revision"] == extension_revision and capability in spec["capabilities"]:
                        if not values or any(pin not in spec["capabilities"][capability] for pin in values):
                            raise ValueError("GPIO endpoint is unavailable to this Pico extension")
                        return None
                raise ValueError("Install the required Pico extension")
            return self.mock_exchange(capability, values)
        request = {"version": 1, "id": uuid4().hex, "board": self.options["board_id"],
                   "capability": capability, "values": values}
        if extension_revision:
            request["extension_revision"] = extension_revision
        try:
            reply = self.serial(request) if self.options["transport"] != "mqtt" else self.network(request)
        except (OSError, termios.error, queue.Empty) as exc:
            self.close()
            if self.options["transport"] != "mqtt":
                detail = getattr(exc, "strerror", None) or str(exc)
                error = f"{self.options['serial_path']}: {detail}"
            else:
                error = "Pico is unavailable"
            self.publish_connection(error)
            raise ValueError(error) from None
        if reply.get("version") != 1 or reply.get("board") != request["board"]:
            error = "Pico identity or protocol version did not match"
            self.publish_connection(error)
            raise ValueError(error)
        self.publish_connection()
        if "error" in reply:
            if capability in (*EXTENDED_CAPABILITIES, "addressable_led_write", "board_command") and reply["error"] == "Unsupported capability":
                raise ValueError(f"Install the updated Pico firmware to enable {capability}")
            raise ValueError(reply["error"])
        return reply["result"]

    def mock_exchange(self, capability, values):
        if capability == "hello":
            additional = [cap for spec in self.mock_extensions.values() for cap in spec["capabilities"]]
            return {"extension_api": extensions.API, "extensions": self.mock_extensions, "capabilities": ["digital_write", "shift_write", "i2c_write", "digital_edges", "analog_read",
                                     "dht_read", "pwm_write", "servo_write", "gpio_edges", "distance_read",
                                     "rc_read", "i2c_transfer", "spi_transfer", "addressable_led_write", *EXTENDED_CAPABILITIES, *additional],
                    "diagnostics": {"pins": self.pin_states,
                                    "pin_status_note": "Simulated pin states; no physical pin readings."}}
        if capability in EXTENDED_CAPABILITIES:
            pin, peer, request = transaction(capability, values)
            for endpoint in values:
                self.pin_states.pop(endpoint, None)
            if capability == "tone_write":
                self.pin_states[pin] = {"mode": "pwm_output", "frequency_hz": request["frequency"],
                                        "duty_cycle": request["duty"]}
            elif capability == "stepper_write":
                self.pin_states[pin] = {"mode": "step_output", "level": False}
                self.pin_states[peer] = {"level": bool(request["direction"])}
            elif capability == "ir_send":
                self.pin_states[pin] = {"level": False}
            return mock_transaction(capability, pin, peer, request)
        if capability == "addressable_led_write":
            if len(values) != 1:
                raise ValueError("An addressable LED write needs one GPIO endpoint")
            pin, request = next(iter(values.items()))
            data, frequency = request["data"], request["frequency"]
            if (type(frequency) is not int or frequency not in (400000, 800000)
                    or not isinstance(data, str) or not re.fullmatch(r"(?:[a-fA-F0-9]{2}){1,4096}", data)):
                raise ValueError("Invalid addressable LED frame")
            self.pin_states[pin] = {"mode": "addressable_led_output", "frequency_hz": frequency}
            return None
        for pin in values:
            self.pin_states.pop(pin, None)
        if capability in {"digital_write", "shift_write", "pwm_write", "servo_write"}:
            for pin, value in values.items():
                state = {"last_written_value": value}
                if capability != "shift_write":
                    if capability == "digital_write" or value in (None, 0, 1):
                        state["level"] = bool(value)
                    else:
                        state["duty_cycle"] = value
                self.pin_states[pin] = state
            return None
        if capability in {"i2c_write", "i2c_transfer"}:
            sda, request = next((pin, value) for pin, value in values.items() if isinstance(value, dict))
            scl = next(pin for pin, value in values.items() if value is None)
            registers = self.registers.setdefault((sda, scl, request["address"]), {})
            if "length" in request:
                start = request["register"]
                default = {0x75: 0x68, 0x3F: 0x40, 0x41: 0xF0, 0x42: 0xB0} if request["address"] in (0x68, 0x69) else {}
                return {sda: [registers.get(index, default.get(index, 0))
                              for index in range(start, start + request["length"])]}
            register, *data = request["data"]
            registers.update(enumerate(data, register))
            return None
        if capability == "spi_transfer":
            request = next(value for value in values.values() if isinstance(value, dict))
            return {pin: request["data"] for pin, value in values.items() if value is None}
        if capability == "digital_edges":
            self.pin_states.update({pin: {"level": True} for pin in values})
            return {pin: {"pressed": False, "edges": []} for pin in values}
        if capability == "gpio_edges":
            self.pin_states.update({pin: {"level": value["pull"] == "up"} for pin, value in values.items()})
            return {pin: {"session": "mock", "level": value["pull"] == "up", "edges": []}
                    for pin, value in values.items()}
        if capability == "dht_read":
            self.pin_states.update({pin: {"mode": "digital_input", "level": True} for pin in values})
            return {pin: {"temperature_c": 22.0, "humidity_percent": 50.0} for pin in values}
        if capability == "distance_read":
            return {pin: min(2000, next(value for value in values.values() if value is not None))
                    for pin, value in values.items() if value is None}
        if capability == "rc_read":
            return {pin: round(value / 4) for pin, value in values.items()}
        if capability == "analog_read":
            self.pin_states.update({pin: {"cached_normalized_value": 0.0} for pin in values})
        return dict.fromkeys(values, 0.0)

    def read_pin_states(self):
        state = self.run("__read_state", {})
        if not state["connected"]:
            return {"status": "unavailable", "pins": {}}
        if not state.get("diagnostics_supported"):
            return {"status": "unsupported", "pins": {}}
        pins = {}
        for pin, reading in state["diagnostics"].get("pins", {}).items():
            if reading.get("mode") == "addressable_led_output":
                pins[pin] = {"mode": "addressable_led_output", "source": "commanded"}
                if reading.get("frequency_hz") in (400000, 800000):
                    pins[pin]["frequency_hz"] = reading["frequency_hz"]
            elif reading.get("cached_normalized_value") is not None:
                pins[pin] = {"voltage": reading["cached_normalized_value"] * 3.3, "source": "cached"}
            elif reading.get("duty_cycle") is not None:
                pins[pin] = {"duty_cycle": reading["duty_cycle"], "source": "commanded"}
            elif type(reading.get("level")) is bool:
                is_input = reading.get("source") == "measured" or reading.get("mode") == "digital_input" or (
                    self.context.mock and "last_written_value" not in reading
                )
                pins[pin] = {"level": reading["level"], "source": "measured" if is_input else "commanded"}
        return {"pins": pins}

    def connect_target(self, target):
        # Device resources are reserved at setup. Never redirect a live interface
        # (and all its attached actuators) to an unclaimed port.
        board = self.options["board_id"]
        transport = self.options["transport"]
        if transport == "mqtt":
            if target == "list":
                return self.topic
            matches = target in {"auto", "id:" + board}
        else:
            path = self.options["serial_path"]
            matches = target in {"auto", path, "port:" + path}
            if target == "list" or target.startswith("id:"):
                if self.context.mock:
                    ports = [(path, board)]
                else:
                    from serial.tools.list_ports import comports
                    ports = [(port.device, port.serial_number) for port in comports()]
                if target == "list":
                    return "\n".join(f"{device} {serial or ''}".strip() for device, serial in ports) or "No ports"
                matches = any(serial and target == "id:" + serial and os.path.realpath(path) == device
                              for device, serial in ports)
        if not matches:
            raise ValueError("Target does not match this device. Change the connection in hardware settings.")
        self.transfer("hello", {})
        return "Connected: " + board

    def command(self, operation, inputs):
        if operation == "disconnect":
            self.close()
            self.paused = True
            return {"output": "Disconnected until next command or device access"}
        if operation == "sleep":
            time.sleep(inputs.get("seconds", 1))
            return {"output": "Wait complete"}
        if operation == "connect":
            return {"output": self.connect_target(inputs.get("target", "auto").strip() or "auto")}
        if operation in {"exec", "eval", "run", "repl", "mount", "umount"}:
            if not self.options.get("allow_python"):
                raise ValueError("Enable remote Python and reinstall Pico firmware")
        values = {**inputs, "command": operation}
        if len(json.dumps(values)) > 8900:
            raise ValueError("Pico command exceeds the 8900-byte encoded payload limit")
        if self.context.mock:
            return {"output": "Simulated: " + operation + " (no code executed)"}
        result = self.transfer("board_command", values)
        if operation in {"reset", "soft_reset", "bootloader"}:
            self.close()
            self.analog_above.clear()
            self.edge_sessions.clear()
        return result

    def run(self, operation, inputs):
        if operation == "_pico_extension_status":
            hello = self.transfer("hello", {})
            return {spec["id"]: extensions.extension_status(hello, spec) for spec in inputs["extensions"]}
        if operation == "_pico_extension_install":
            if self.context.mock:
                state = extensions.extension_status(self.transfer("hello", {}), inputs)
                if state == "install_required":
                    self.mock_extensions[inputs["id"]] = {
                        key: inputs[key] for key in ("version", "revision", "capabilities")
                    }
                    return "current"
                return state
            return extensions.install(self, inputs)
        if operation == "_check_firmware_mqtt":
            return {"available": wireless_update.available(self)}
        if operation == "update_firmware_mqtt":
            return wireless_update.install(self)
        if operation not in {"__read_state", "check_connection", "install_firmware"}:
            return self.command(operation, inputs)
        if operation == "check_connection":
            if self.paused:
                return
            try:
                gpio_pin = self.options.get("monitor_gpio", "none")
                if gpio_pin != "none":
                    self.exchange("gpio_edges", {gpio_pin: self.monitor_request})
                analog_pins = self.options.get("monitor_analog", [])
                if analog_pins:
                    readings = self.exchange("analog_read", dict.fromkeys(analog_pins))
                    self.context.publish(readings)
            except (ValueError, RuntimeError, OSError) as exc:
                self.publish_connection(str(exc))
                return
            if time.monotonic() - self.last_connection_check < 5:
                return
            self.last_connection_check = time.monotonic()
        if operation == "install_firmware":
            return self.install_firmware()
        state = {"board_id": self.options["board_id"], "transport": self.options["transport"]}
        inspect = operation == "__read_state"
        if inspect:
            if self.options["transport"] == "mqtt":
                state["connection"] = {"broker": self.options["broker"], "port": self.options["port"],
                                       "tls": self.options.get("tls", False),
                                       "request_topic": self.topic + "/request", "reply_topic": self.topic + "/reply"}
            else:
                state["connection"] = {"serial_path": self.options["serial_path"], "baud_rate": 115200}
        started = time.monotonic()
        try:
            reply = self.exchange("hello", {"inspect": True} if inspect else {})
        except (ValueError, OSError) as exc:
            self.publish_connection(str(exc))
            state.update(connected=False, error=str(exc))
        else:
            self.publish_connection()
            state["connected"] = True
            if isinstance(reply, dict) and "capabilities" in reply:
                state["capabilities"] = reply["capabilities"]
            if inspect:
                state["round_trip_ms"] = round((time.monotonic() - started) * 1000, 2)
                state["diagnostics_supported"] = isinstance(reply, dict) and "diagnostics" in reply
                if state["diagnostics_supported"]:
                    state["diagnostics"] = reply["diagnostics"]
                else:
                    state["diagnostics_note"] = "Install the updated Pico firmware to enable board diagnostics and pin status."
        if inspect:
            if self.context.mock:
                state["simulated"] = True
            return state

    def firmware_usb_port(self):
        try:
            from serial.tools.list_ports import comports
        except ImportError:
            raise ValueError("Install PinPilot's backend requirements to enable firmware upload") from None
        transport = self.options["transport"]
        path = self.options["serial_path"] if transport == "serial" else self.options.get("firmware_usb_path")
        if not path:
            raise ValueError("Set the USB serial device path for firmware upload")
        serial_path = os.path.realpath(path)
        if not any(port.device == serial_path and (port.vid, port.pid) == (0x2E8A, 0x0005) for port in comports()):
            raise ValueError(f"No MicroPython Pico was found at {path}. Connect it over USB in normal mode.")
        return path

    def install_firmware(self):
        if self.context.mock:
            raise ValueError("Firmware upload requires PinPilot to run in real hardware mode")
        path = self.firmware_usb_port()
        transport = self.options["transport"]
        if transport == "mqtt" and not self.options.get("wifi_ssid"):
            raise ValueError("Set the Pico Wi-Fi network name before installing MQTT firmware")

        # The device lock holds while the updater temporarily owns the serial port.
        self.close()
        with tempfile.TemporaryDirectory(prefix="pinpilot-firmware-") as directory:
            settings = Path(directory) / "settings.py"
            options = firmware.usb_options(self.context.instance_id, self.options) if transport == "mqtt" else self.options
            settings.write_text(firmware_settings(options), encoding="utf-8")
            command = [sys.executable, "-m", "mpremote", "connect", path, "resume",
                       *usb_install_args(options, settings), "reset"]
            try:
                # The board can print secrets to its console. Keep updater output private.
                subprocess.run(command, env={**os.environ, "XDG_CONFIG_HOME": directory},
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=40)
            except subprocess.TimeoutExpired:
                raise ValueError("Firmware upload timed out. Reconnect the Pico and try again.") from None
            except (OSError, subprocess.CalledProcessError):
                raise ValueError("Firmware upload failed. Check USB port permissions and close any serial monitor.") from None

    def close(self):
        if self.fd is not None:
            # Cancel queued writes so closing an unresponsive port can return promptly.
            with suppress(termios.error):
                termios.tcflush(self.fd, termios.TCOFLUSH)
            os.close(self.fd)
            self.fd = None
            self.buffer = b""
        if self.client:
            self.client.disconnect()
            self.client.loop_stop()
            self.client = None
        self.ready = queue.Queue(maxsize=1)
        self.responses = queue.Queue(maxsize=32)


def open_device(kind, options, context):
    return Pico(options, context)
