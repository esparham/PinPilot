"""Use the stock device contracts with interface transactions in place of Pi I/O."""

from collections import deque
from contextlib import suppress
from statistics import median
from uuid import uuid4

from gpiozero.pins.mock import MockFactory, MockPWMPin

from backend.plugins.core import gpio_identifiers as ids
from backend.plugins.runtime.gpiozero_factory import create_driver, invoke_driver, read_driver


class InterfaceOutput:
    """Stage GPIO Zero state and send one batch per action."""

    def __init__(self, kind, options, context):
        self.kind, self.options, self.context = kind, options, context
        supports_pwm = bool(context.terminal_capabilities) and all(
            "pwm_write" in capabilities for capabilities in context.terminal_capabilities.values()
        )
        self.capability = "digital_write"
        if kind in {"servo", "angular_servo"}:
            self.capability = "servo_write"
        elif supports_pwm and (kind == "rgb_led" or options.get("pwm")):
            self.capability = "pwm_write"

        self.factory = MockFactory(pin_class=MockPWMPin)
        pins = [4, 5, 6, 12, 13][:len(context.terminals)]
        self.driver = create_driver(kind, pins, options, None, pin_factory=self.factory)
        self.pins = [self.factory.pin(pin) for pin in pins]
        try:
            self.flush()
        except Exception:
            self.driver.close()
            raise

    def flush(self):
        values = {terminal: pin.state for terminal, pin in zip(self.context.terminals, self.pins)}
        for pin in self.pins:
            pin.clear_states()
        if self.capability == "digital_write":
            if any(value not in (0, 1) for value in values.values()):
                raise ValueError("This digital interface requires each output channel to be fully on or off")
            values = {name: bool(value) for name, value in values.items()}
        self.context.access(self.capability, values)
        state = read_driver(self.kind, self.driver, self.options)
        self.context.publish_status(state)
        self.context.publish({"value": state["value"]})

    def run(self, action, parameters):
        previous = self.driver.value
        last_color = getattr(self.driver, "_last_color", None)
        try:
            result = invoke_driver(self.kind, self.driver, self.options, self.context.mock, action, parameters)
            self.flush()
        except Exception:
            self.driver.value = previous
            if last_color is not None:
                self.driver._last_color = last_color
            raise
        return result

    def close(self):
        try:
            with suppress(ValueError, RuntimeError):
                if self.capability == "servo_write":
                    self.context.access(self.capability, dict.fromkeys(self.context.terminals))
                elif self.kind == "motor":
                    self.driver.stop()
                    self.flush()
                else:
                    self.driver.off()
                    self.flush()
        finally:
            self.driver.close()


class EdgeStream:
    """Consume ordered, timestamped edges captured by the interface."""

    def __init__(self, context, pull, debounce=0):
        self.context = context
        self.request = dict.fromkeys(context.terminals, {
            "pull": pull, "debounce_us": round(debounce * 1_000_000), "subscription": uuid4().hex,
        })
        self.session = None

    def read(self):
        try:
            states = self.context.access("gpio_edges", self.request)
        except (ValueError, RuntimeError):
            self.session = None
            raise
        session = tuple(states[terminal]["session"] for terminal in self.request)
        edges = sorted((order, terminal, tick, level) for terminal, state in states.items()
                       for order, tick, level in state["edges"])
        reset = session != self.session or any(state.get("overflow") for state in states.values())
        self.session = session
        return {terminal: state["level"] for terminal, state in states.items()}, [] if reset else edges, reset


class InterfaceSwitch:
    def __init__(self, kind, options, context):
        self.context = context
        self.pull_up = kind != "pir" and options.get("pull_up", True)
        self.stream = EdgeStream(context, "none" if kind == "pir" else ("up" if self.pull_up else "down"),
                                 options.get("bounce_time", 0))
        self.port = ids.PRESSED if kind == "button_v2" else "value"
        self.events = (ids.MOTION_CLEARED, ids.MOTION) if kind == "pir" else (ids.RELEASED, ids.PRESSED)

    def publish(self, high):
        active = high != self.pull_up
        state = {self.port: active}
        self.context.publish(state)
        return state

    def run(self, operation, parameters):
        levels, edges, _ = self.stream.read()
        for _, _, _, level in edges:
            state = self.publish(level)
            self.context.emit(self.events[state[self.port]], state if self.port == "value" else {})
        return self.publish(next(iter(levels.values())))


class InterfaceEncoder:
    def __init__(self, options, context):
        self.context = context
        self.stream = EdgeStream(context, "up", options["bounce_time"])
        self.encoder = None
        self.options = {**options, "bounce_time": 0}
        self.factory = MockFactory()

    def run(self, operation, parameters):
        levels, edges, reset = self.stream.read()
        if reset:
            steps = self.encoder.steps if self.encoder else 0
            self.close()
            self.encoder = create_driver("rotary_encoder", [4, 5], self.options, None, pin_factory=self.factory)
            self.encoder.steps = steps
        pins = {"A": self.encoder.a.pin, "B": self.encoder.b.pin}
        for _, terminal, _, level in edges:
            pin = pins[terminal]
            pin.drive_high() if level else pin.drive_low()
        if reset:
            for terminal, level in levels.items():
                pin = pins[terminal]
                pin.drive_high() if level else pin.drive_low()
            self.encoder.steps = steps
            self.encoder.when_rotated = self.event(ids.ROTATED)
            self.encoder.when_rotated_clockwise = self.event(ids.CLOCKWISE)
            self.encoder.when_rotated_counter_clockwise = self.event(ids.COUNTERCLOCKWISE)
        for pin in pins.values():
            pin.clear_states()
        self.context.publish({"value": self.encoder.steps})

    def event(self, name):
        def handle():
            state = {"value": self.encoder.steps}
            self.context.publish(state)
            self.context.emit(name, state)
        return handle

    def close(self):
        if self.encoder is not None:
            self.encoder.close()


class InterfaceMeasurement:
    def __init__(self, kind, options, context):
        self.kind, self.options, self.context = kind, options, context
        self.samples = deque(maxlen=options.get("queue_len", 1))
        self.light = None

    def run(self, operation, parameters):
        if self.kind == "distance":
            limit = self.options["max_distance"]
            result = self.context.access("distance_read", {"TRIG": round(limit / 171.5 * 1_000_000), "ECHO": None})
            duration = result["ECHO"]
            state = {"distance_m": limit if duration < 0 else round(min(limit, duration * 0.0001715), 3)}
        else:
            limit = self.options["charge_time_limit"]
            duration = self.context.access("rc_read", {"SIGNAL": round(limit * 1_000_000)})["SIGNAL"]
            self.samples.append(0 if duration < 0 else max(0, 1 - duration / (limit * 1_000_000)))
            level = median(self.samples)
            light = level > self.options["threshold"]
            state = {"level": level, "light": light}
            if self.light is not None and light != self.light:
                self.context.emit(ids.LIGHT if light else ids.DARK, {"level": level})
            self.light = light
        self.context.publish(state)
        return state


class InterfaceI2C:
    def __init__(self, context, capability="i2c_transfer"):
        self.access = context.access
        self.capability = capability

    def write_byte(self, address, value):
        self.write(address, [value])

    def write_byte_data(self, address, register, value):
        self.write(address, [register, value])

    def write(self, address, data):
        self.access(self.capability, {"SDA": {"address": address, "data": data}, "SCL": None})

    def read_byte_data(self, address, register):
        return self.read_i2c_block_data(address, register, 1)[0]

    def read_i2c_block_data(self, address, register, length):
        return self.access("i2c_transfer", {
            "SDA": {"address": address, "register": register, "length": length}, "SCL": None,
        })["SDA"]

    def close(self):
        pass


class InterfaceSPI:
    def __init__(self, context, speed=500_000, mode=0):
        self.access = context.access
        self.speed, self.mode = speed, mode

    def xfer2(self, values):
        return self.access("spi_transfer", {
            "MOSI": {"data": values, "speed": self.speed, "mode": self.mode},
            "MISO": None, "SCLK": "clock", "CS": "select",
        })["MISO"]

    def close(self):
        pass

    def adc(self, channel):
        _, high, low = self.xfer2([1, (8 | channel) << 4, 0])
        return ((high & 3) << 8 | low) / 1023


class InterfaceBusDevice:
    def __init__(self, kind, options, context):
        self.kind, self.options, self.context = kind, options, context
        self.bus = InterfaceI2C(context) if kind == "i2c_custom" else InterfaceSPI(
            context, options.get("max_speed_hz", 500_000), options.get("mode", 0))
        self.above = None

    def run(self, action, parameters):
        if self.kind != "mcp3008":
            return invoke_driver(self.kind, self.bus, self.options, self.context.mock, action, parameters)
        channel = self.options[ids.CHANNEL]
        level = self.bus.adc(channel)
        state = {ids.LEVEL: level, ids.CHANNEL: channel}
        above = level >= self.options["threshold"]
        self.context.publish(state)
        if self.above is not None and self.above != above:
            self.context.emit(ids.ABOVE_THRESHOLD if above else ids.BELOW_THRESHOLD, state)
        self.above = above
        return state


def open_gpio_interface(kind, options, context):
    if kind in {"relay", "buzzer", "led_board", "led_bar_graph", "motor", "rgb_led", "servo", "angular_servo"}:
        return InterfaceOutput(kind, options, context)
    if kind in {"i2c_custom", "spi_custom", "mcp3008"}:
        return InterfaceBusDevice(kind, options, context)
    if kind in {"button", "pir"}:
        return InterfaceSwitch(kind, options, context)
    if kind == "rotary_encoder":
        return InterfaceEncoder(options, context)
    if kind in {"distance", "light_sensor"}:
        return InterfaceMeasurement(kind, options, context)
    raise ValueError(f"{kind} does not implement a hardware interface connection")
