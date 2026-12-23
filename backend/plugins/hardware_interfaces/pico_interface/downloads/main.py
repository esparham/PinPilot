"""PinPilot MicroPython firmware for Raspberry Pi Pico family boards."""

import json
import gc
from binascii import unhexlify
import machine
import os
import select
import sys
import time
from array import array

from machine import ADC, PWM, Pin, SoftI2C, SoftSPI, UART, disable_irq, enable_irq, time_pulse_us
from settings import BOARD_ID, TRANSPORT

GPIO = set(range(23)) | {26, 27, 28}
ADC_PINS = {26, 27, 28}
outputs, buttons, analog, dht_cache = {}, {}, {}, {}
session = os.urandom(4).hex()
edge_inputs, pwm_outputs = {}, {}
pin_modes = {}
edge_order = 0
EDGE_LIMIT = 128
MAX_REQUEST_BYTES = 9216  # A 1024-pixel RGBW frame uses 8192 hex characters.
CAPABILITIES = ("digital_write", "shift_write", "i2c_write", "digital_edges", "analog_read", "dht_read",
                "pwm_write", "servo_write", "gpio_edges", "distance_read", "rc_read", "i2c_transfer", "spi_transfer", "addressable_led_write")
OUTPUT_WRITES = ("digital_write", "shift_write", "pwm_write", "servo_write", "i2c_write", "addressable_led_write")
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


def clear_pwm(pin):
    current = pwm_outputs.pop(pin, None)
    if current and not any((other % 16) // 2 == (pin % 16) // 2 for other in pwm_outputs):
        current[0].deinit()


def prepare(pin):
    clear_input(pin)
    clear_pwm(pin)
    outputs.pop(pin, None)
    pin_modes.pop(pin, None)


def pwm_write(numbers, values, servo):
    frequency = 50 if servo else 1000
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
        elif pin in dht_cache:
            model, sampled_at, reading = dht_cache[pin]
            state.update(mode="dht", model=model, cached_reading=reading,
                         sample_age_ms=time.ticks_diff(time.ticks_ms(), sampled_at))
        pins["GP" + str(pin)] = state
    return {"firmware": "PinPilot Pico", "diagnostics_version": 1,
            "micropython": sys.version, "platform": sys.platform, "machine": os.uname().machine,
            "unique_id": machine.unique_id().hex(), "cpu_frequency_hz": machine.freq(),
            "ticks_ms": time.ticks_ms(), "session": session,
            "memory_free_bytes": gc.mem_free(), "memory_allocated_bytes": gc.mem_alloc(),
            "status_led": led_value if status_led is not None else None, "pins": pins,
            "pin_status_note": "Snapshot only. Null levels are unknown. Untracked pins may be unused or used by buses or timed sensors. Analog and DHT values are cached; inspection does not configure pins or consume events."}


def exchange(capability, values):
    if capability == "hello":
        result = {"capabilities": CAPABILITIES}
        if values.get("inspect"):
            result["diagnostics"] = diagnostics()
        return result
    numbers = {key: int(key[2:]) for key in values if key.startswith("GP")}
    if len(numbers) != len(values) or any(pin not in GPIO for pin in numbers.values()):
        raise ValueError("Unknown GPIO endpoint")
    if capability == "addressable_led_write":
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
        pin_modes[pin] = "addressable_led_output"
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
                sensor = getattr(dht, model)(Pin(pin))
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
    try:
        capability = request["capability"]
        reply["result"] = exchange(capability, request["values"])
    except (TypeError, KeyError, ValueError, OSError) as exc:
        reply["error"] = str(exc)
    last_contact = time.ticks_ms()
    if "error" not in reply and capability in OUTPUT_WRITES:
        if last_activity is None or time.ticks_diff(last_contact, last_activity) >= 500:
            last_activity = last_contact
    return json.dumps(reply)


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
                line = bytearray()
            elif len(line) <= MAX_REQUEST_BYTES:
                line.extend(data)


def wireless():
    import network
    from umqtt.simple import MQTTClient
    from settings import WIFI_SSID, WIFI_PASSWORD, MQTT_HOST, MQTT_PORT, MQTT_USERNAME, MQTT_PASSWORD

    topic = ("pinpilot/pico/" + BOARD_ID).encode()
    client = MQTTClient(BOARD_ID.encode(), MQTT_HOST, port=MQTT_PORT, user=MQTT_USERNAME or None,
                        password=MQTT_PASSWORD or None, keepalive=30)
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    def receive(topic_in, payload):
        if reply := response(payload):
            client.publish(topic + b"/reply", reply.encode())

    client.set_callback(receive)
    while True:
        try:
            if not wlan.isconnected():
                wlan.connect(WIFI_SSID, WIFI_PASSWORD)
                deadline = time.ticks_add(time.ticks_ms(), 15000)
                while not wlan.isconnected():
                    tick()
                    time.sleep_ms(20)
                    if time.ticks_diff(deadline, time.ticks_ms()) <= 0:
                        raise OSError("Wi-Fi connection timed out")
            client.connect()
            client.subscribe(topic + b"/request")
            last_ping = time.ticks_ms()
            while wlan.isconnected():
                tick()
                client.check_msg()
                if time.ticks_diff(time.ticks_ms(), last_ping) >= 10000:
                    client.ping()
                    last_ping = time.ticks_ms()
                time.sleep_ms(5)
        except OSError:
            pass
        finally:
            if client.sock:
                client.sock.close()
        for _ in range(100):
            tick()
            time.sleep_ms(20)


if TRANSPORT == "mqtt":
    wireless()
else:
    serial()
