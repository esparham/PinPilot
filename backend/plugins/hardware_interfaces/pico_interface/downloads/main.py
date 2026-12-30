"""PinPilot MicroPython firmware for Raspberry Pi Pico family boards."""

import json
import gc
from binascii import unhexlify
import machine
import os
import select
import sys
import time
import settings
from array import array

from machine import ADC, PWM, Pin, SoftI2C, SoftSPI, UART, disable_irq, enable_irq, time_pulse_us
from settings import BOARD_ID, TRANSPORT

GPIO = set(range(23)) | {26, 27, 28}
ADC_PINS = {26, 27, 28}
outputs, buttons, analog, dht_cache, dht_lines = {}, {}, {}, {}, {}
session = os.urandom(4).hex()
edge_inputs, pwm_outputs = {}, {}
pin_modes = {}
led_frequencies = {}
pio_programs = None
edge_order = 0
EDGE_LIMIT = 128
MAX_REQUEST_BYTES = 9216  # A 1024-pixel RGBW frame uses 8192 hex characters.
EXTENSION_API = 1
EXTENSION_DIRECTORY = "/pinpilot_extensions"
BUILTIN_ADDRESSABLE_LED = getattr(settings, "BUILTIN_ADDRESSABLE_LED", True)
extensions, extension_handlers = {}, {}
CAPABILITIES = ("board_command", "digital_write", "shift_write", "i2c_write", "digital_edges", "analog_read", "dht_read",
                "pwm_write", "servo_write", "gpio_edges", "distance_read", "rc_read", "i2c_transfer", "spi_transfer",
                "uart_transfer", "onewire_transfer", "tone_write", "stepper_write", "encoder_read", "frequency_read", "ir_send")
if BUILTIN_ADDRESSABLE_LED:
    CAPABILITIES += ("addressable_led_write",)
OUTPUT_WRITES = ("digital_write", "shift_write", "pwm_write", "servo_write", "i2c_write", "addressable_led_write", "tone_write", "stepper_write", "ir_send")
try:
    status_led = Pin("LED", Pin.OUT, value=0)
except (ValueError, OSError):
    status_led = None
led_value = False
last_contact = None
last_activity = None


class EdgeInput:
    def __init__(self, number, request):
        pull = {"none": None, "up": Pin.PULL_UP, "down": Pin.PULL_DOWN}[request["pull"]]
        self.pin = Pin(number, Pin.IN, pull)
        self.request = request
        self.debounce = request["debounce_us"]
        self.level = self.pin.value()
        self.last = time.ticks_add(time.ticks_us(), -self.debounce)
        self.buffers = [(array("I", [0] * EDGE_LIMIT), array("I", [0] * EDGE_LIMIT), bytearray(EDGE_LIMIT))
                        for _ in range(2)]
        self.times, self.orders, self.levels = self.buffers[0]
        self.active_buffer = 0
        self.count = 0
        self.overflow = False
        self.pin.irq(self.edge, Pin.IRQ_RISING | Pin.IRQ_FALLING, hard=True)

    def edge(self, pin):
        global edge_order
        tick = time.ticks_us()
        level = pin.value()
        if level == self.level or time.ticks_diff(tick, self.last) < self.debounce:
            return
        self.last = tick
        self.level = level
        index = self.count
        if index == EDGE_LIMIT:
            self.overflow = True
            return
        self.times[index] = tick
        self.orders[index] = edge_order
        self.levels[index] = level
        edge_order = (edge_order + 1) & 0x1fffffff
        self.count = index + 1

    def snapshot(self):
        self.edge(self.pin)
        snapshot = (self.active_buffer, self.count, self.level, self.overflow)
        self.active_buffer = 1 - self.active_buffer
        self.times, self.orders, self.levels = self.buffers[self.active_buffer]
        self.count = 0
        self.overflow = False
        return snapshot

    def drain(self, snapshot):
        buffer, count, level, overflow = snapshot
        times, orders, levels = self.buffers[buffer]
        edges = [[orders[i], times[i], levels[i]] for i in range(count)]
        return {"session": session, "level": bool(level), "edges": edges, "overflow": overflow}


def clear_input(pin):
    capture = edge_inputs.pop(pin, None)
    if capture is not None:
        capture.pin.irq(handler=None)
    buttons.pop(pin, None)
    analog.pop(pin, None)
    dht_cache.pop(pin, None)
    dht_lines.pop(pin, None)


def clear_pwm(pin):
    current = pwm_outputs.pop(pin, None)
    if current and not any((other % 16) // 2 == (pin % 16) // 2 for other in pwm_outputs):
        current[0].deinit()


def prepare(pin):
    clear_input(pin)
    clear_pwm(pin)
    outputs.pop(pin, None)
    pin_modes.pop(pin, None)
    led_frequencies.pop(pin, None)


def pwm_write(numbers, values, servo, frequency=None):
    frequency = frequency or (50 if servo else 1000)
    if any((value is not None or not servo) and (type(value) not in (int, float) or not 0 <= value <= 1)
           for value in values.values()):
        raise ValueError("PWM duty must be between 0 and 1")
    active = {numbers[key] for key, value in values.items() if value not in (None, 0, 1)}
    channels = {pin: setting[1] for pin, setting in pwm_outputs.items() if pin not in numbers.values()}
    for pin in active:
        if any(other % 16 == pin % 16 or ((other % 16) // 2 == (pin % 16) // 2 and rate != frequency)
               for other, rate in channels.items()):
            raise ValueError("PWM pin shares a channel or has a conflicting frequency. Choose another pin.")
        channels[pin] = frequency
    for key, pin in numbers.items():
        if pin not in active:
            output(pin, int(bool(values[key])))
    for key, pin in numbers.items():
        if pin in active:
            if pin not in pwm_outputs or pwm_outputs[pin][1] != frequency:
                prepare(pin)
                pwm_outputs[pin] = (PWM(Pin(pin), freq=frequency, duty_u16=round(values[key] * 65535)), frequency)
            else:
                pwm_outputs[pin][0].duty_u16(round(values[key] * 65535))



def tick():
    global led_value, last_contact, last_activity
    now = time.ticks_ms()
    # PinPilot checks the link every five seconds. Allow a missed check.
    if last_contact is not None and time.ticks_diff(now, last_contact) >= 12000:
        last_contact = last_activity = None
    if status_led is not None:
        if last_contact is None:
            lit = now % 2000 < 120
        else:
            lit = last_activity is None or time.ticks_diff(now, last_activity) >= 120
        if lit != led_value:
            status_led.value(lit)
            led_value = lit
    for entry in buttons.values():
        reading = not entry[0].value()
        if reading != entry[1]:
            entry[1:3] = [reading, now]
        elif reading != entry[3] and time.ticks_diff(now, entry[2]) >= 20:
            entry[3] = reading
            if len(entry[4]) == 32:
                entry[4].pop(0)
            entry[4].append(reading)
    for entry in analog.values():
        if time.ticks_diff(now, entry[2]) >= 50:
            entry[1] = entry[0].read_u16() / 65535
            entry[2] = now


def output(pin, value):
    if pin not in outputs:
        prepare(pin)
        outputs[pin] = Pin(pin, Pin.OUT, value=value)
    else:
        outputs[pin].value(value)


def diagnostics():
    pins = {}
    for pin in sorted(set(range(23)) | ADC_PINS):
        state = {"mode": pin_modes.get(pin, "untracked"), "level": None}
        if TRANSPORT == "uart" and pin in (0, 1):
            state["mode"] = "transport_uart"
        elif pin in led_frequencies:
            state["frequency_hz"] = led_frequencies[pin]
        elif pin in outputs:
            state.update(mode="digital_output", level=bool(outputs[pin].value()))
        elif pin in pwm_outputs:
            pwm, frequency = pwm_outputs[pin]
            state.update(mode="pwm_output", frequency_hz=frequency, duty_cycle=pwm.duty_u16() / 65535)
        elif pin in edge_inputs:
            capture = edge_inputs[pin]
            state.update(mode="digital_input", level=bool(capture.pin.value()),
                         pull=capture.request["pull"], debounce_us=capture.debounce,
                         pending_edges=capture.count, overflow=capture.overflow)
        elif pin in buttons:
            entry = buttons[pin]
            state.update(mode="digital_input", level=bool(entry[0].value()), pull="up",
                         pressed=entry[3], pending_edges=len(entry[4]))
        elif pin in analog:
            state.update(mode="analog_input", cached_normalized_value=analog[pin][1])
        elif pin in dht_lines:
            state.update(mode="dht", level=bool(dht_lines[pin].value()), source="measured")
            if pin in dht_cache:
                model, sampled_at, reading = dht_cache[pin]
                state.update(model=model, cached_reading=reading,
                             sample_age_ms=time.ticks_diff(time.ticks_ms(), sampled_at))
        pins["GP" + str(pin)] = state
    return {"firmware": "PinPilot Pico", "diagnostics_version": 1,
            "micropython": sys.version, "platform": sys.platform, "machine": os.uname().machine,
            "unique_id": machine.unique_id().hex(), "cpu_frequency_hz": machine.freq(),
            "ticks_ms": time.ticks_ms(), "session": session,
            "memory_free_bytes": gc.mem_free(), "memory_allocated_bytes": gc.mem_alloc(),
            "status_led": led_value if status_led is not None else None, "pins": pins,
            "pin_status_note": "Snapshot only. Null levels are unknown. Untracked pins may be unused or used by buses or timed sensors. Analog and DHT values are cached; inspection does not configure pins or consume events."}


def bounded_int(value, minimum, maximum):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError("Integer outside supported range")
    return value


def byte_data(value):
    if not isinstance(value, list) or len(value) > 256:
        raise ValueError("Expected up to 256 bytes")
    return bytes(bounded_int(item, 0, 255) for item in value)


def get_pio_programs():
    global pio_programs
    import rp2
    if pio_programs is not None:
        return pio_programs

    @rp2.asm_pio()
    def pulse_counter():
        wrap_target()
        wait(0, pin, 0)
        wait(1, pin, 0)
        jmp(x_dec, "next")
        label("next")
        wrap()

    @rp2.asm_pio()
    def quadrature_counter():
        wrap_target()
        wait(0, pin, 0)
        wait(1, pin, 0)
        jmp(pin, "forward")
        mov(x, invert(x))
        jmp(x_dec, "invert_back")
        label("invert_back")
        mov(x, invert(x))
        jmp("next")
        label("forward")
        jmp(x_dec, "next")
        label("next")
        wrap()

    @rp2.asm_pio(set_init=rp2.PIO.OUT_LOW)
    def pulses():
        pull(block)
        mov(x, osr)
        label("step")
        set(pins, 1) [9]
        set(pins, 0) [9]
        jmp(x_dec, "step") [9]
        label("done")
        jmp("done")

    pio_programs = pulse_counter, quadrature_counter, pulses
    return pio_programs


def timed_counter(pin, direction, window):
    # PIO counts independently of Python and transport activity during the sample.
    import rp2
    pulse_counter, quadrature_counter, _ = get_pio_programs()
    source = Pin(pin, Pin.IN)
    kwargs = {"in_base": source}
    if direction is not None:
        kwargs["jmp_pin"] = Pin(direction, Pin.IN)
    sm = rp2.StateMachine(0, pulse_counter if direction is None else quadrature_counter,
                          freq=10_000_000, **kwargs)
    sm.exec("set(x, 0)")
    start = time.ticks_us()
    sm.active(1)
    try:
        time.sleep_ms(window)
    finally:
        sm.active(0)
    elapsed = time.ticks_diff(time.ticks_us(), start)
    sm.exec("mov(isr, x)")
    sm.exec("push()")
    count = (-sm.get()) & 0xffffffff
    if count >= 0x80000000:
        count -= 0x100000000
    return count, elapsed


def step_pulses(pin, steps, frequency):
    import rp2
    _, _, pulses = get_pio_programs()

    # Thirty PIO cycles per pulse.
    sm = rp2.StateMachine(0, pulses, freq=frequency * 30, set_base=Pin(pin))
    sm.put(steps - 1)
    sm.active(1)
    try:
        time.sleep_us((steps * 1_000_000 + frequency - 1) // frequency + 100)
    finally:
        sm.active(0)
        Pin(pin, Pin.OUT, value=0)


def extended_exchange(capability, numbers, values):
    requests = [key for key, value in values.items() if isinstance(value, dict)]
    if len(requests) != 1:
        raise ValueError("Expected one request object")
    key = requests[0]
    pin, request = numbers[key], values[key]
    peers = [other for other in values if other != key]
    needs_peer = capability in ("uart_transfer", "stepper_write", "encoder_read")
    if len(peers) != int(needs_peer) or (peers and values[peers[0]] is not None):
        raise ValueError("Invalid endpoint arrangement")
    peer = numbers[peers[0]] if peers else None
    if capability == "tone_write":
        frequency = bounded_int(request["frequency"], 10, 100000)
        pwm_write(numbers, {key: request["duty"]}, False, frequency)
        return None
    if capability == "uart_transfer":
        rate = bounded_int(request["baudrate"], 1200, 1000000)
        data = byte_data(request.get("data", []))
        length = bounded_int(request.get("length", 0), 0, 256)
        timeout = bounded_int(request.get("timeout_ms", 100), 1, 500)
        uart_id = (pin // 4 + pin // 8) % 2
        if pin % 4 != 0 or peer % 4 != 1 or (peer // 4 + peer // 8) % 2 != uart_id:
            raise ValueError("Invalid hardware UART TX/RX pins")
        if TRANSPORT == "uart" and uart_id == 0:
            raise ValueError("UART0 is reserved for PinPilot transport")
        if len(data) * 10000 > rate * 500:
            raise ValueError("UART write exceeds 500 ms")
        for number in numbers.values():
            prepare(number)
        uart = UART(uart_id, baudrate=rate, tx=Pin(pin), rx=Pin(peer), timeout=500, timeout_char=0)
        try:
            if data and uart.write(data) != len(data):
                raise OSError("Incomplete UART write")
            received = bytearray()
            deadline = time.ticks_add(time.ticks_ms(), timeout)
            while len(received) < length and time.ticks_diff(deadline, time.ticks_ms()) > 0:
                available = uart.any()
                if available:
                    received.extend(uart.read(min(available, length - len(received))) or b"")
                else:
                    time.sleep_ms(1)
            return {peers[0]: list(received)}
        finally:
            uart.deinit()
    if capability == "onewire_transfer":
        import onewire
        data = byte_data(request.get("data", []))
        length = bounded_int(request.get("length", 0), 0, 256)
        if request.get("scan", False):
            prepare(pin)
            pin_modes[pin] = "onewire"
            return {key: [list(rom) for rom in onewire.OneWire(Pin(pin)).scan()]}
        prepare(pin)
        pin_modes[pin] = "onewire"
        bus = onewire.OneWire(Pin(pin))
        if not bus.reset():
            raise OSError("No 1-Wire presence pulse")
        for byte in data:
            bus.writebyte(byte)
        return {key: [bus.readbyte() for _ in range(length)]}
    if capability == "stepper_write":
        steps = bounded_int(request["steps"], 1, 100000)
        frequency = bounded_int(request["frequency"], 100, 100000)
        direction = bounded_int(request["direction"], 0, 1)
        if steps * 2 > frequency:
            raise ValueError("Stepper batch exceeds 500 ms")
        prepare(pin)
        output(peer, direction)
        time.sleep_us(10)
        step_pulses(pin, steps, frequency)
        pin_modes[pin] = "step_output"
        return None
    if capability in ("encoder_read", "frequency_read"):
        window = bounded_int(request.get("window_ms", 100), 1, 500)
        for number in numbers.values():
            prepare(number)
        count, elapsed = timed_counter(pin, peer, window)
        pin_modes[pin] = "counter_input"
        if peer is not None:
            pin_modes[peer] = "counter_direction"
        return {key: count if needs_peer else count * 1000000 / elapsed}
    if capability == "ir_send":
        durations = request["durations_us"]
        if (not isinstance(durations, list) or not 1 <= len(durations) <= 256
                or any(type(duration) is not int or not 1 <= duration <= 100000 for duration in durations)
                or sum(durations) > 500000):
            raise ValueError("Invalid IR pulse sequence")
        pwm_write(numbers, {key: 1 / 3}, False, 38000)
        pwm = pwm_outputs[pin][0]
        try:
            for index, duration in enumerate(durations):
                pwm.duty_u16(21845 if index % 2 == 0 else 0)
                time.sleep_us(duration)
        finally:
            output(pin, 0)
        return None
    raise ValueError("Unsupported capability")


# Keep user code separate from the protocol's globals. This is not a sandbox.
console = {"__name__": "__main__"}
pending = None


class RemoteFolder:
    """Read-only UTF-8 snapshot, mounted through MicroPython's VFS protocol."""
    def __init__(self, files):
        self.files = {}
        self.dirs = {""}
        for path, data in files.items():
            parts = path.split("/")
            if any(part in ("", ".", "..") for part in parts) or not isinstance(data, str):
                raise ValueError("Invalid text file")
            self.files[path] = data
            for i in range(1, len(parts)):
                self.dirs.add("/".join(parts[:i]))

    def mount(self, readonly, mkfs):
        pass

    def umount(self):
        pass

    def stat(self, path):
        name = path.strip("/")
        if name not in self.files and name not in self.dirs:
            raise OSError(2)
        return (0x4000 if name in self.dirs else 0x8000, 0, 0, 0, 0, 0,
                len(self.files.get(name, "").encode()), 0, 0, 0)

    def ilistdir(self, path):
        prefix = path.strip("/")
        if prefix:
            prefix += "/"
        for name in list(self.files) + list(self.dirs):
            if name.startswith(prefix) and name != prefix and "/" not in name[len(prefix):]:
                yield name[len(prefix):], self.stat(name)[0], 0

    def open(self, path, mode="r"):
        import io
        if mode not in ("r", "rt", "rb"):
            raise OSError(30)
        name = path.strip("/")
        if name not in self.files:
            raise OSError(2)
        text = self.files[name]
        return io.BytesIO(text.encode()) if mode == "rb" else io.StringIO(text)


def python_command(command, source):
    output = []

    def capture(*args, sep=" ", end="\n"):
        if sum(len(s) for s in output) < 2048:
            output.append((sep.join(str(arg) for arg in args) + end)[:2048])

    scope = {"__name__": "__main__"} if command == "run" else console
    scope["print"] = capture
    try:
        if command in ("eval", "repl"):
            try:
                value = eval(source, scope)
            except SyntaxError:
                if command == "eval":
                    raise
                exec(source, scope)
            else:
                if value is not None or command == "eval":
                    capture(repr(value))
        else:
            exec(source, scope)
        return "".join(output)[:2048]
    finally:
        scope.pop("print", None)


def board_command(values):
    global pending
    command = values["command"]
    if command == "info":
        return str(os.uname())
    if command == "df":
        fs = os.statvfs("/")
        return "%d free / %d total bytes" % (fs[0] * fs[3], fs[0] * fs[2])
    if command == "ls":
        return "\n".join(os.listdir("/"))[:2048]
    if command == "gc":
        gc.collect()
        return "%d bytes free" % gc.mem_free()
    if command in ("reset", "soft_reset", "bootloader"):
        pending = getattr(machine, command)
        return "Accepted: " + command
    import settings
    if not getattr(settings, "ALLOW_PYTHON", False):
        raise ValueError("Enable remote Python and reinstall firmware")
    if command == "umount":
        os.umount("/remote")
        return "Unmounted /remote"
    source = values["source"]
    if command == "mount":
        os.mount(RemoteFolder(json.loads(source)), "/remote", readonly=True)
        return "Mounted /remote"
    if command == "exec" and values.get("no_follow"):
        pending = lambda: python_command(command, source)
        return "Accepted: exec"
    if command in ("eval", "exec", "repl", "run"):
        return python_command(command, source)
    raise ValueError("Unknown board command")


def after_reply():
    global pending
    if pending:
        action = pending
        pending = None
        time.sleep_ms(100)
        try:
            action()
        except Exception:
            # Detached code has no response channel.
            pass


def record_addressable_led(pin, frequency):
    pin_modes[pin] = "addressable_led_output"
    led_frequencies[pin] = frequency


def load_extension(path, fallback):
    with open(path) as file:
        descriptor = json.loads(file.readline()[2:])
        source = file.read()
    capabilities = descriptor["capabilities"]
    if descriptor["loader_api"] != EXTENSION_API or not capabilities:
        raise ValueError("Incompatible Pico extension")
    if descriptor["id"] in extensions or any(name in CAPABILITIES or name in extension_handlers for name in capabilities):
        raise ValueError("Pico extension capability already registered")
    namespace = {"__name__": "pinpilot_extension"}
    exec(source, namespace)
    handlers = namespace["handlers"]({"prepare": prepare, "record_addressable_led": record_addressable_led})
    if set(handlers) != set(capabilities) or not all(callable(handler) for handler in handlers.values()):
        raise ValueError("Pico extension handlers do not match the manifest")
    for capability, handler in handlers.items():
        extension_handlers[capability] = (descriptor["revision"], capabilities[capability], handler)
    extensions[descriptor["id"]] = {
        "version": descriptor["version"], "revision": descriptor["revision"], "fallback": fallback,
    }


def load_extensions():
    try:
        files = os.listdir(EXTENSION_DIRECTORY)
    except OSError:
        return
    slots = sorted({name[:-3] if name.endswith(".py") else name[:-4]
                    for name in files if name.endswith(".py") or name.endswith(".bak")})
    errors = {}
    for slot in slots[:8]:
        prefix = EXTENSION_DIRECTORY + "/" + slot
        for suffix in (".py", ".bak"):
            if slot + suffix not in files:
                continue
            try:
                load_extension(prefix + suffix, suffix == ".bak")
                break
            except Exception:
                errors[slot] = "Extension failed to load"
        gc.collect()
    return errors


def exchange(capability, values, revision=None):
    if capability == "firmware_update" and firmware_update is not None:
        return firmware_update.request(values)
    if capability == "board_command":
        return {"output": board_command(values)}
    if capability == "hello":
        result = {"capabilities": CAPABILITIES + tuple(extension_handlers),
                  "extension_api": EXTENSION_API, "extensions": extensions,
                  "extension_errors": extension_errors}
        if values.get("inspect"):
            result["diagnostics"] = diagnostics()
        return result
    numbers = {key: int(key[2:]) for key in values if key.startswith("GP")}
    if len(numbers) != len(values) or any(pin not in GPIO for pin in numbers.values()):
        raise ValueError("Unknown GPIO endpoint")
    if capability in ("uart_transfer", "onewire_transfer", "tone_write", "stepper_write", "encoder_read", "frequency_read", "ir_send"):
        return extended_exchange(capability, numbers, values)
    if capability in extension_handlers:
        installed, pins, handler = extension_handlers[capability]
        if revision != installed and not (revision is None and capability == "addressable_led_write"):
            raise ValueError("Install the required Pico extension version")
        if not numbers or any(key not in pins or TRANSPORT == "uart" and pin in (0, 1)
                              for key, pin in numbers.items()):
            raise ValueError("GPIO endpoint is unavailable to this Pico extension")
        return handler(numbers, values)
    if revision is not None and not (capability == "addressable_led_write" and BUILTIN_ADDRESSABLE_LED):
        raise ValueError("Install the required Pico extension")
    if capability == "addressable_led_write" and BUILTIN_ADDRESSABLE_LED:
        if len(values) != 1:
            raise ValueError("An addressable LED write needs one GPIO endpoint")
        key = next(iter(values))
        request = values[key]
        frequency, data = request["frequency"], request["data"]
        timings = {800000: (400, 850, 800, 450), 400000: (500, 2000, 1200, 1300)}
        if (type(frequency) is not int or frequency not in timings or not isinstance(data, str)
                or not 2 <= len(data) <= 8192 or len(data) % 2):
            raise ValueError("Invalid addressable LED frame")
        frame = unhexlify(data)
        pin = numbers[key]
        prepare(pin)
        signal = Pin(pin, Pin.OUT, value=0)
        machine.bitstream(signal, 0, timings[frequency], frame)
        time.sleep_us(300)
        record_addressable_led(pin, frequency)
        return None
    if capability == "shift_write":
        data_pins = [key for key, value in values.items() if type(value) is int and 0 <= value <= 255]
        clocks = [key for key, value in values.items() if value == "clock"]
        latches = [key for key, value in values.items() if value == "latch"]
        if len(values) != 3 or not (len(data_pins) == len(clocks) == len(latches) == 1):
            raise ValueError("A shift write needs a byte, a clock pin and a latch pin")
        byte = values[data_pins[0]]
        data, clock, latch = numbers[data_pins[0]], numbers[clocks[0]], numbers[latches[0]]
        output(latch, 0)
        for bit in range(7, -1, -1):
            output(clock, 0)
            output(data, (byte >> bit) & 1)
            output(clock, 1)
        output(latch, 1)
        return None
    if capability in ("i2c_write", "i2c_transfer"):
        data_pins = [key for key, value in values.items() if isinstance(value, dict)]
        clocks = [key for key, value in values.items() if value is None]
        if len(values) != 2 or not (len(data_pins) == len(clocks) == 1):
            raise ValueError("An I²C operation needs SDA and SCL")
        key = data_pins[0]
        request = values[key]
        address = request["address"]
        if type(address) is not int or not 8 <= address <= 119:
            raise ValueError("Invalid I²C address")
        for pin in numbers.values():
            prepare(pin)
        bus = SoftI2C(sda=Pin(numbers[key]), scl=Pin(numbers[clocks[0]]), freq=100_000, timeout=100_000)
        pin_modes.update({numbers[key]: "i2c_sda", numbers[clocks[0]]: "i2c_scl"})
        if capability == "i2c_transfer" and "length" in request:
            length = request["length"]
            if type(length) is not int or not 1 <= length <= 32:
                raise ValueError("Invalid I²C read length")
            return {key: list(bus.readfrom_mem(address, request["register"], length))}
        data = request["data"]
        if not isinstance(data, list) or not 1 <= len(data) <= 32:
            raise ValueError("Invalid I²C write length")
        if bus.writeto(address, bytes(data)) != len(data):
            raise OSError("I²C peripheral did not acknowledge the full write")
        return None
    if capability == "spi_transfer":
        writes = [key for key, value in values.items() if isinstance(value, dict)]
        reads = [key for key, value in values.items() if value is None]
        clocks = [key for key, value in values.items() if value == "clock"]
        selects = [key for key, value in values.items() if value == "select"]
        if len(values) != 4 or not (len(writes) == len(reads) == len(clocks) == len(selects) == 1):
            raise ValueError("An SPI transfer needs MOSI, MISO, SCLK and CS")
        request = values[writes[0]]
        speed, mode, data = request["speed"], request["mode"], request["data"]
        if (type(speed) is not int or not 1 <= speed <= 10_000_000 or type(mode) is not int or mode not in range(4)
                or not isinstance(data, list) or not 1 <= len(data) <= 128):
            raise ValueError("Invalid SPI transfer settings")
        frame = bytes(data)
        for pin in numbers.values():
            prepare(pin)
        select_pin = Pin(numbers[selects[0]], Pin.OUT, value=1)
        bus = SoftSPI(baudrate=speed, polarity=mode >> 1, phase=mode & 1,
                      sck=Pin(numbers[clocks[0]]), mosi=Pin(numbers[writes[0]]), miso=Pin(numbers[reads[0]]))
        pin_modes.update({numbers[writes[0]]: "spi_mosi", numbers[reads[0]]: "spi_miso",
                          numbers[clocks[0]]: "spi_clock", numbers[selects[0]]: "spi_select"})
        received = bytearray(len(frame))
        select_pin.off()
        try:
            bus.write_readinto(frame, received)
        finally:
            select_pin.on()
        return {reads[0]: list(received)}
    if capability in ("pwm_write", "servo_write"):
        pwm_write(numbers, values, capability == "servo_write")
        return None
    if capability == "gpio_edges":
        for key, pin in numbers.items():
            request = values[key]
            if type(request["debounce_us"]) is not int or not 0 <= request["debounce_us"] <= 1_000_000:
                raise ValueError("Invalid debounce interval")
            if pin not in edge_inputs or edge_inputs[pin].request != request:
                prepare(pin)
                edge_inputs[pin] = EdgeInput(pin, request)
        flags = disable_irq()
        try:
            snapshots = {key: edge_inputs[pin].snapshot() for key, pin in numbers.items()}
        finally:
            enable_irq(flags)
        return {key: edge_inputs[pin].drain(snapshots[key]) for key, pin in numbers.items()}
    if capability == "distance_read":
        triggers = [key for key, value in values.items() if type(value) is int and 1 <= value <= 120_000]
        echoes = [key for key, value in values.items() if value is None]
        if len(values) != 2 or len(triggers) != 1 or len(echoes) != 1:
            raise ValueError("Distance input needs a trigger, echo and timeout")
        trigger, echo = numbers[triggers[0]], numbers[echoes[0]]
        prepare(echo)
        source = Pin(echo, Pin.IN, Pin.PULL_DOWN)
        pin_modes[echo] = "distance_echo"
        output(trigger, 0)
        time.sleep_us(2)
        output(trigger, 1)
        time.sleep_us(10)
        output(trigger, 0)
        return {echoes[0]: time_pulse_us(source, 1, values[triggers[0]])}
    if capability == "rc_read":
        state = {}
        if any(type(value) is not int or not 1 <= value <= 1_000_000 for value in values.values()):
            raise ValueError("Invalid RC charge timeout")
        for key, pin in numbers.items():
            output(pin, 0)
            time.sleep_ms(100)
            prepare(pin)
            source = Pin(pin, Pin.IN, Pin.PULL_DOWN)
            pin_modes[pin] = "rc_input"
            start = time.ticks_us()
            while not source.value() and time.ticks_diff(time.ticks_us(), start) < values[key]:
                pass
            state[key] = time.ticks_diff(time.ticks_us(), start) if source.value() else -1
        return state
    if capability == "digital_write":
        if any(type(value) is not bool for value in values.values()):
            raise ValueError("Expected boolean output values")
        # Turn off inactive channels before turning on active channels.
        for key in sorted(values, key=values.get):
            output(numbers[key], values[key])
        return None
    if capability == "analog_read":
        if any(pin not in ADC_PINS for pin in numbers.values()):
            raise ValueError("Expected ADC pin")
        for pin in numbers.values():
            if pin not in analog:
                prepare(pin)
                adc = ADC(Pin(pin))
                analog[pin] = [adc, adc.read_u16() / 65535, time.ticks_ms()]
        return {key: analog[pin][1] for key, pin in numbers.items()}
    if capability == "digital_edges":
        state = {}
        for key, pin in numbers.items():
            if pin not in buttons:
                prepare(pin)
                source = Pin(pin, Pin.IN, Pin.PULL_UP)
                reading = not source.value()
                buttons[pin] = [source, reading, time.ticks_ms(), reading, []]
            entry = buttons[pin]
            state[key] = {"pressed": entry[3], "edges": entry[4][:], "session": session}
            entry[4].clear()
        return state
    if capability == "dht_read":
        import dht

        if any(model not in ("DHT11", "DHT22") for model in values.values()):
            raise ValueError("Unsupported DHT model")
        state = {}
        for key, pin in numbers.items():
            model = values[key]
            now = time.ticks_ms()
            cached = dht_cache.get(pin)
            if not cached or cached[0] != model or time.ticks_diff(now, cached[1]) >= 2000:
                prepare(pin)
                source = Pin(pin, Pin.IN, Pin.PULL_UP)
                dht_lines[pin] = source
                sensor = getattr(dht, model)(source)
                sensor.measure()
                reading = {"temperature_c": sensor.temperature(), "humidity_percent": sensor.humidity()}
                cached = dht_cache[pin] = (model, now, reading)
            state[key] = cached[2]
        return state
    raise ValueError("Unsupported capability")


def response(line):
    global last_contact, last_activity
    try:
        request = json.loads(line)
        if request["version"] != 1 or request["board"] != BOARD_ID:
            return None
        reply = {"id": request["id"], "version": 1, "board": BOARD_ID}
    except (ValueError, TypeError, KeyError):
        return None
    capability = request.get("capability")
    try:
        reply["result"] = exchange(capability, request["values"], request.get("extension_revision"))
        encoded = json.dumps(reply)
    except Exception as exc:
        reply.pop("result", None)
        reply["error"] = str(exc)[:512] or type(exc).__name__
        encoded = json.dumps(reply)
    last_contact = time.ticks_ms()
    if "error" not in reply and capability in OUTPUT_WRITES:
        if last_activity is None or time.ticks_diff(last_contact, last_activity) >= 500:
            last_activity = last_contact
    return encoded


def serial():
    # The wired GPIO transport reserves GP0 and GP1 on the Pico.
    uart = UART(0, baudrate=115200, tx=Pin(0), rx=Pin(1)) if TRANSPORT == "uart" else None
    if uart:
        GPIO.discard(0)
        GPIO.discard(1)
    # Read individual bytes so USB text decoding cannot wait for additional input.
    source = uart if uart is not None else sys.stdin.buffer
    sink = uart if uart is not None else sys.stdout.buffer
    poll = select.poll()
    poll.register(source, select.POLLIN)
    line = bytearray()
    while True:
        tick()
        events = poll.poll(5)
        if events and events[0][1] & select.POLLIN:
            data = source.read(1)
            if not data:
                continue
            if data == b"\n":
                if 0 < len(line) <= MAX_REQUEST_BYTES and (reply := response(line)):
                    sink.write(("\n" + reply + "\n").encode())
                    after_reply()
                line = bytearray()
            elif len(line) <= MAX_REQUEST_BYTES:
                line.extend(data)


def wireless():
    import network
    from umqtt.simple import MQTTClient, MQTTException
    from settings import WIFI_SSID, WIFI_PASSWORD, MQTT_HOST, MQTT_PORT, MQTT_USERNAME, MQTT_PASSWORD

    topic = ("pinpilot/pico/" + BOARD_ID).encode()
    client = MQTTClient(BOARD_ID.encode(), MQTT_HOST, port=MQTT_PORT, user=MQTT_USERNAME or None,
                        password=MQTT_PASSWORD or None, keepalive=30)
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    def receive(topic_in, payload):
        if reply := response(payload):
            try:
                client.publish(topic + b"/reply", reply.encode())
            finally:
                if firmware_update is not None:
                    firmware_update.after_reply()
            after_reply()

    client.set_callback(receive)
    while True:
        try:
            if trial:
                feed_trial()
            if not wlan.isconnected():
                wlan.connect(WIFI_SSID, WIFI_PASSWORD)
                deadline = time.ticks_add(time.ticks_ms(), 15000)
                while not wlan.isconnected():
                    if trial:
                        feed_trial()
                    tick()
                    time.sleep_ms(20)
                    if time.ticks_diff(deadline, time.ticks_ms()) <= 0:
                        raise OSError("Wi-Fi connection timed out")
            client.connect()
            client.subscribe(topic + b"/request")
            last_ping = time.ticks_ms()
            while wlan.isconnected():
                if trial:
                    feed_trial()
                tick()
                client.check_msg()
                if time.ticks_diff(time.ticks_ms(), last_ping) >= 10000:
                    client.ping()
                    last_ping = time.ticks_ms()
                time.sleep_ms(5)
        except (OSError, MQTTException):
            pass
        finally:
            if client.sock:
                client.sock.close()
        for _ in range(100):
            tick()
            time.sleep_ms(20)


firmware_update = None
trial = __name__ == "pinpilot_trial"
if __name__ in ("pinpilot_app", "pinpilot_trial") and getattr(settings, "UPDATE_KEY", None):
    from pinpilot_ota import FirmwareUpdate, feed_trial

    firmware_update = FirmwareUpdate(settings.UPDATE_KEY, machine.reset, trial)
    CAPABILITIES += ("firmware_update",)

extension_errors = load_extensions() or {}

if TRANSPORT == "mqtt":
    wireless()
else:
    serial()
