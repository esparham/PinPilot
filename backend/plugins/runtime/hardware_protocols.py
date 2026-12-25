"""Local Linux implementations of the extended hardware interface protocol.

Consumer plugins can use HardwareProtocols with their declared terminal-to-BCM
mapping and OS resource claims. Remote connections use the same exchange API.
"""

import fcntl
import os
import select
import socket
import struct
import termios
import time
from pathlib import Path


CAPABILITIES = ("uart_transfer", "onewire_transfer", "tone_write", "stepper_write",
                "encoder_read", "frequency_read", "ir_send")


def integer(value, minimum, maximum):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f"Expected an integer between {minimum} and {maximum}")
    return value


def byte_data(value):
    if not isinstance(value, list) or len(value) > 256:
        raise ValueError("Expected up to 256 bytes")
    return bytes(integer(item, 0, 255) for item in value)


def transaction(capability, values):
    requests = [(key, value) for key, value in values.items() if isinstance(value, dict)]
    if capability not in CAPABILITIES or len(requests) != 1:
        raise ValueError("Expected one request object for an extended hardware capability")
    key, request = requests[0]
    peers = [other for other in values if other != key]
    needs_peer = capability in ("uart_transfer", "stepper_write", "encoder_read")
    if len(peers) != int(needs_peer) or any(values[other] is not None for other in peers):
        raise ValueError("Invalid endpoint arrangement")
    peer = peers[0] if peers else None
    if capability == "uart_transfer":
        baudrate = integer(request["baudrate"], 1200, 1000000)
        data = byte_data(request.get("data", []))
        integer(request.get("length", 0), 0, 256)
        integer(request.get("timeout_ms", 100), 1, 500)
        if len(data) * 10000 > baudrate * 500:
            raise ValueError("UART write exceeds 500 ms")
    elif capability == "onewire_transfer":
        byte_data(request.get("data", []))
        integer(request.get("length", 0), 0, 256)
        if type(request.get("scan", False)) is not bool:
            raise ValueError("1-Wire scan must be boolean")
    elif capability == "tone_write":
        integer(request["frequency"], 10, 100000)
        duty = request["duty"]
        if type(duty) not in (int, float) or not 0 <= duty <= 1:
            raise ValueError("Duty must be between 0 and 1")
    elif capability == "stepper_write":
        steps = integer(request["steps"], 1, 100000)
        frequency = integer(request["frequency"], 100, 100000)
        integer(request["direction"], 0, 1)
        if steps * 2 > frequency:
            raise ValueError("Stepper batch exceeds 500 ms")
    elif capability in ("encoder_read", "frequency_read"):
        integer(request.get("window_ms", 100), 1, 500)
    else:
        durations = request["durations_us"]
        if (not isinstance(durations, list) or not 1 <= len(durations) <= 256
                or any(type(duration) is not int or not 1 <= duration <= 100000 for duration in durations)
                or sum(durations) > 500000):
            raise ValueError("Invalid IR pulse sequence")
    return key, peer, request


def mock_transaction(capability, key, peer, request):
    if capability == "uart_transfer":
        return {peer: request.get("data", [])[:request.get("length", 0)]}
    if capability == "onewire_transfer":
        return {key: [] if request.get("scan") else [0] * request.get("length", 0)}
    if capability in ("encoder_read", "frequency_read"):
        return {key: 0}
    return None


def one_wire(master, request):
    """Submit one atomic Linux W1 connector transaction to a configured master."""
    master_id = int(Path(master).name.removeprefix("w1_bus_master"))
    scanning = request.get("scan", False)
    data = byte_data(request.get("data", []))
    length = request.get("length", 0)

    def command(opcode, payload=b""):
        return struct.pack("=BBH", opcode, 0, len(payload)) + payload

    # W1_CMD_SEARCH, or reset/write/read under one kernel master lock.
    commands = [(2, b"")] if scanning else [(5, b"")]
    if not scanning:
        if data:
            commands.append((1, data))
        if length:
            commands.append((0, bytes(length)))
    payload = b"".join(command(opcode, data) for opcode, data in commands)
    message = struct.pack("=BBHII", 4, 0, len(payload), master_id, 0) + payload
    sequence = 1
    connector = struct.pack("=IIIIHH", 3, 1, sequence, 0, len(message), 0) + message
    result = []
    acknowledged = set()
    read_received = not scanning and not length
    with socket.socket(socket.AF_NETLINK, socket.SOCK_DGRAM, 11) as netlink:
        netlink.bind((0, 0))
        netlink.settimeout(1)
        pid = netlink.getsockname()[0]
        header = struct.pack("=IHHII", 16 + len(connector), 3, 1, sequence, pid)
        netlink.sendto(header + connector, (0, 0))
        while len(acknowledged) < len(commands) or not read_received:
            packet, sender = netlink.recvfrom(8192)
            if sender[0] != 0:
                continue
            offset = 0
            while offset + 16 <= len(packet):
                size, msg_type, _, _, _ = struct.unpack_from("=IHHII", packet, offset)
                if size < 16 or offset + size > len(packet):
                    raise OSError("Malformed 1-Wire netlink response")
                body = packet[offset + 16:offset + size]
                offset += (size + 3) & ~3
                if msg_type == 2:
                    error, = struct.unpack_from("=i", body)
                    if error:
                        raise OSError(-error, os.strerror(-error))
                    continue
                if len(body) < 36:
                    continue
                idx, val, seq, ack, _, _ = struct.unpack_from("=IIIIHH", body)
                if (idx, val, seq) != (3, 1, sequence):
                    continue
                _, status, _, bus, _ = struct.unpack_from("=BBHII", body, 20)
                if bus != master_id:
                    continue
                opcode, _, count = struct.unpack_from("=BBH", body, 32)
                if status:
                    raise OSError(status, os.strerror(status))
                received = body[36:36 + count]
                if count:
                    if len(received) != count:
                        raise OSError("Truncated 1-Wire response")
                    if scanning:
                        result.extend(list(received[i:i + 8]) for i in range(0, count, 8))
                        read_received = ack == 0
                    else:
                        result = list(received)
                        read_received = True
                elif scanning and opcode == 2 and ack == 0:
                    read_received = True
                else:
                    acknowledged.add(opcode)
    return result


class HardwareProtocols:
    """Exchange protocol requests through a parent interface or local Linux drivers."""

    def __init__(self, context, terminals, *, uart_path=None, onewire_master=None,
                 counter_path=None, ir_path=None):
        self.context = context
        self.terminals = terminals
        self.paths = {"uart_transfer": uart_path, "onewire_transfer": onewire_master,
                      "encoder_read": counter_path, "frequency_read": counter_path,
                      "ir_send": ir_path}
        self.outputs = {}
        if not context.access:
            claimed_pins = set(context.pins)
            claimed_paths = set()
            for resource in context.resources:
                if resource["type"] == "gpio":
                    claimed_pins.add(resource["pin"])
                elif resource["type"] == "os":
                    claimed_pins.update(resource.get("pins", []))
                    claimed_paths.add(os.path.realpath(resource["path"]))
            if not set(terminals.values()) <= claimed_pins:
                raise ValueError("Local protocol terminals must use claimed GPIO pins")
            if any(path and os.path.realpath(path) not in claimed_paths for path in self.paths.values()):
                raise ValueError("Local protocol paths must be declared as OS resource claims")

    def exchange(self, capability, values):
        key, peer, request = transaction(capability, values)
        if self.context.access:
            return self.context.access(capability, values)
        if not set(values) <= self.terminals.keys():
            raise ValueError("Unknown local protocol terminal")
        if self.context.mock:
            return mock_transaction(capability, key, peer, request)
        pin = self.terminals[key]
        path = self.paths.get(capability)
        if capability in self.paths and not path:
            raise ValueError(f"Configure the Linux device path for {capability}")
        if capability == "uart_transfer":
            return {peer: self.uart(path, request)}
        if capability == "onewire_transfer":
            return {key: one_wire(path, request)}
        if capability == "tone_write":
            from gpiozero import PWMOutputDevice
            if pin not in self.outputs:
                self.outputs[pin] = PWMOutputDevice(pin, frequency=request["frequency"])
            self.outputs[pin].frequency = request["frequency"]
            self.outputs[pin].value = request["duty"]
        elif capability == "stepper_write":
            direction = self.terminals[peer]
            for number in (pin, direction):
                if number in self.outputs:
                    self.outputs.pop(number).close()
            self.stepper(pin, direction, request)
        elif capability in ("encoder_read", "frequency_read"):
            counter = Path(path)
            before = int(counter.read_text())
            start = time.monotonic()
            time.sleep(request.get("window_ms", 100) / 1000)
            count = int(counter.read_text()) - before
            return {key: count if capability == "encoder_read" else count / (time.monotonic() - start)}
        elif capability == "ir_send":
            self.ir_send(path, request["durations_us"])
        return None

    @staticmethod
    def uart(path, request):
        baud = getattr(termios, f"B{request['baudrate']}", None)
        if baud is None:
            raise ValueError("Baud rate is not supported by the Linux serial driver")
        handle = os.open(path, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        try:
            settings = termios.tcgetattr(handle)
            settings[:4] = [0, 0, termios.CS8 | termios.CREAD | termios.CLOCAL, 0]
            settings[4:6] = [baud, baud]
            settings[6][termios.VMIN] = 0
            settings[6][termios.VTIME] = 0
            termios.tcsetattr(handle, termios.TCSANOW, settings)
            data = byte_data(request.get("data", []))
            deadline = time.monotonic() + 0.5
            while data:
                if not select.select([], [handle], [], max(0, deadline - time.monotonic()))[1]:
                    raise TimeoutError("UART write timed out")
                written = os.write(handle, data)
                if not written:
                    raise OSError("UART write made no progress")
                data = data[written:]
            termios.tcdrain(handle)
            received = bytearray()
            length = request.get("length", 0)
            deadline = time.monotonic() + request.get("timeout_ms", 100) / 1000
            while len(received) < length and time.monotonic() < deadline:
                if not select.select([handle], [], [], max(0, deadline - time.monotonic()))[0]:
                    break
                data = os.read(handle, length - len(received))
                if not data:
                    break
                received.extend(data)
            return list(received)
        finally:
            os.close(handle)

    @staticmethod
    def stepper(pin, direction_pin, request):
        from gpiozero import Device, DigitalOutputDevice
        from gpiozero.pins.lgpio import LGPIOFactory, lgpio
        from backend.plugins.runtime.gpiozero_factory import release_gpio_pins
        Device.ensure_pin_factory()
        factory = Device.pin_factory
        if not isinstance(factory, LGPIOFactory):
            raise ValueError("Local stepper pulse trains require the lgpio pin factory")
        period = round(1000000 / request["frequency"])
        try:
            with DigitalOutputDevice(direction_pin, initial_value=bool(request["direction"])), DigitalOutputDevice(pin):
                lgpio.tx_pulse(factory._handle, pin, period // 2, period - period // 2,
                               pulse_cycles=request["steps"])
                deadline = time.monotonic() + 1
                try:
                    while lgpio.tx_busy(factory._handle, pin, lgpio.TX_PWM):
                        if time.monotonic() >= deadline:
                            raise TimeoutError("Stepper pulse train timed out")
                        time.sleep(0.001)
                finally:
                    lgpio.tx_pulse(factory._handle, pin, 0, 0)
        finally:
            release_gpio_pins((pin, direction_pin))

    @staticmethod
    def ir_send(path, durations):
        # Linux LIRC pulse mode expects a sequence starting and ending with a mark.
        trailing_space = durations[-1] if len(durations) % 2 == 0 else 0
        marks = durations[:-1] if trailing_space else durations
        with open(path, "wb", buffering=0) as device:
            fcntl.ioctl(device, 0x40046911, struct.pack("=I", 2))  # LIRC_SET_SEND_MODE
            fcntl.ioctl(device, 0x40046913, struct.pack("=I", 38000))  # LIRC_SET_SEND_CARRIER
            data = struct.pack(f"={len(marks)}I", *marks)
            if device.write(data) != len(data):
                raise OSError("Incomplete IR transfer")
        time.sleep(trailing_space / 1000000)

    def close(self):
        from backend.plugins.runtime.gpiozero_factory import release_gpio_pins
        for output in self.outputs.values():
            output.close()
        release_gpio_pins(self.outputs)
        self.outputs.clear()
