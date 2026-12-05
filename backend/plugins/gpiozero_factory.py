"""Driver construction and state for PinPilot's legacy GPIO Zero plugins."""

import colorsys
import re
import sys
from math import isfinite
from time import monotonic, sleep
from typing import Any

from gpiozero.exc import PinInvalidState
from gpiozero.pins.mock import MockChargingPin, MockFactory, MockTriggerPin
from gpiozero import Device, AngularServo, Button, Buzzer, DistanceSensor, DigitalOutputDevice, LEDBarGraph, LEDBoard, LEDCharDisplay, LightSensor, MCP3008, MotionSensor, Motor, PWMLED, RGBLED, Robot, RotaryEncoder, Servo, TrafficLights
from backend.plugins import gpio_identifiers as ids


DEFAULT_LIGHT_CHARGE_TIME = 0.1


class DimmableLED(PWMLED):
    def __init__(self, pin, *, active_high: bool, initial_value: float) -> None:
        self._last_brightness = 1.0
        super().__init__(pin, active_high=active_high, initial_value=initial_value)

    def _write(self, value):
        super()._write(value)
        if value > 0:
            self._last_brightness = value

    def on(self):
        self.value = self._last_brightness


class ColorRememberingRGBLED(RGBLED):
    def __init__(self, *pins, active_high, initial_value, pin_factory):
        self._last_color = (1, 1, 1)
        super().__init__(*pins, pwm=True, active_high=active_high, initial_value=initial_value,
                         pin_factory=pin_factory)

    @RGBLED.value.setter
    def value(self, color):
        color = tuple(color)
        RGBLED.value.fset(self, color)
        if any(color):
            self._last_color = color

    def on(self):
        self.value = self._last_color


class LGPIOLightSensor(LightSensor):
    def _read(self):
        # LGPIO cancels edge detection when the pin switches direction.
        pin = self.pin
        pin.output_with_state(False)
        sleep(0.1)
        limit = self.charge_time_limit
        start = monotonic()
        # Match GPIO Zero's pull-down so an open input stays low.
        pin.input_with_pull('down')
        while monotonic() - start < limit:
            if pin.state:
                return max(0.0, 1.0 - (monotonic() - start) / limit)
            sleep(0.0001)
        return 0.0


def factory_for(kind: str):
    def create(*, pins, options, on_event):
        return create_driver(kind, pins, options, on_event)
    create.gpiozero = True
    return create


def rgb_channels(value):
    if not isinstance(value, (list, tuple)) or len(value) != 3 or any(
        type(channel) not in (int, float) or not 0 <= channel <= 1 for channel in value
    ):
        raise ValueError("RGB value must contain three numbers between 0 and 1")
    return tuple(value)


def hex_rgb_channels(value: str) -> tuple[float, float, float]:
    match = re.fullmatch(r"#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", value.strip())
    if not match:
        raise ValueError("Color must be a three- or six-digit hex value")
    hex_color = match[1]
    if len(hex_color) == 3:
        hex_color = "".join(digit * 2 for digit in hex_color)
    red, green, blue = bytes.fromhex(hex_color)
    return red / 255, green / 255, blue / 255


def rgb_pin_factory():
    Device.ensure_pin_factory()
    factory = Device.pin_factory
    backend = sys.modules.get("gpiozero.pins.lgpio")
    if backend is not None and isinstance(factory, backend.LGPIOFactory) and factory.pin_class is backend.LGPIOPin:
        class FractionalPWMPin(backend.LGPIOPin):
            def _set_state(self, value):
                if self._pwm is None:
                    return super()._set_state(value)
                frequency, _ = self._pwm
                duty_cycle = value * 100
                # GPIO Zero truncates to whole percentages even though lgpio accepts fractions.
                try:
                    backend.lgpio.tx_pwm(self.factory._handle, self._number, frequency, duty_cycle)
                except backend.lgpio.error as exc:
                    raise PinInvalidState(f"Invalid state {value} for pin {self!r}") from exc
                self._pwm = frequency, duty_cycle

        factory.pin_class = FractionalPWMPin
    return factory


def release_gpio_pins(pins):
    backend = sys.modules.get("gpiozero.pins.lgpio")
    factory = Device.pin_factory
    if backend is None or not isinstance(factory, backend.LGPIOFactory):
        return
    # GPIO Zero resets LGPIO pins to inputs on close but leaves their lines claimed.
    for bcm in pins:
        for _, info in factory.board_info.find_pin(bcm):
            if info not in factory.pins:
                continue
            try:
                backend.lgpio.gpio_free(factory._handle, bcm)
            except backend.lgpio.error as exc:
                if str(exc) != backend.lgpio.error_text(backend.lgpio.GPIO_NOT_ALLOCATED):
                    raise
            del factory.pins[info]


def create_driver(kind: str, pins: list[int], options: dict[str, Any], on_event: Any) -> Any:
    if kind == "led":
        obj = DimmableLED(pins[0], active_high=bool(options.get("active_high", True)),
                          initial_value=float(options.get("initial_value", 0.0)))
    elif kind == "rgb_led":
        color = rgb_channels(options.get("initial_value", (0, 0, 0)))
        obj = ColorRememberingRGBLED(*pins, active_high=bool(options.get("active_high", True)),
                                    initial_value=color, pin_factory=rgb_pin_factory())
    elif kind == "led_board": obj = LEDBoard(*pins, pwm=bool(options.get("pwm", True)))
    elif kind == "led_bar_graph": obj = LEDBarGraph(*pins, pwm=bool(options.get("pwm", True)))
    elif kind == "led_char_display":
        obj = LEDCharDisplay(*pins[:7], dp=pins[7], active_high=bool(options.get("active_high", True)))
    elif kind == "traffic_lights": obj = TrafficLights(*pins[:3])
    elif kind == "button":
        obj = Button(pins[0], pull_up=bool(options.get("pull_up", True)), bounce_time=float(options.get("bounce_time", 0.05)))
        obj.when_pressed = on_event(ids.PRESSED) if on_event else None
        obj.when_released = on_event(ids.RELEASED) if on_event else None
    elif kind == "rotary_encoder":
        threshold_steps = options.get("threshold_steps", [0, 0])
        if isinstance(threshold_steps, int):
            threshold_steps = [threshold_steps, threshold_steps]
        if not isinstance(threshold_steps, (list, tuple)) or len(threshold_steps) != 2:
            raise ValueError("Rotary encoder threshold_steps must be a two-value range")
        obj = RotaryEncoder(pins[0], pins[1], wrap=bool(options.get("wrap", False)), max_steps=int(options.get("max_steps", 0)), threshold_steps=tuple(int(value) for value in threshold_steps), bounce_time=float(options.get("bounce_time", 0.0)))
        obj.when_rotated = on_event(ids.ROTATED) if on_event else None
        obj.when_rotated_clockwise = on_event(ids.CLOCKWISE) if on_event else None
        obj.when_rotated_counter_clockwise = on_event(ids.COUNTERCLOCKWISE) if on_event else None
    elif kind == "relay": obj = DigitalOutputDevice(pins[0], active_high=bool(options.get("active_high", True)), initial_value=False)
    elif kind == "buzzer": obj = Buzzer(pins[0], active_high=bool(options.get("active_high", True)))
    elif kind == "pir":
        obj = MotionSensor(pins[0], queue_len=1)
        obj.when_motion = on_event(ids.MOTION) if on_event else None
        obj.when_no_motion = on_event(ids.MOTION_CLEARED) if on_event else None
    elif kind == "light_sensor":
        charge_time_limit = float(options.get("charge_time_limit", DEFAULT_LIGHT_CHARGE_TIME))
        if not isfinite(charge_time_limit) or charge_time_limit <= 0:
            raise ValueError("Light sensor charge time limit must be finite and positive")
        Device.ensure_pin_factory()
        factory = Device.pin_factory
        sensor_class = LightSensor
        backend = sys.modules.get("gpiozero.pins.lgpio")
        if isinstance(factory, MockFactory):
            factory = MockFactory()
            factory.pin(pins[0], pin_class=MockChargingPin, charge_time=charge_time_limit / 4)
        elif backend is not None and isinstance(factory, backend.LGPIOFactory):
            sensor_class = LGPIOLightSensor
        obj = sensor_class(pins[0], pin_factory=factory, threshold=float(options.get("threshold", 0.1)),
                           queue_len=int(options.get("queue_len", 5)), charge_time_limit=charge_time_limit)
        obj.when_dark = on_event(ids.DARK) if on_event else None
        obj.when_light = on_event(ids.LIGHT) if on_event else None
    elif kind == "mcp3008":
        obj = MCP3008(channel=int(options.get(ids.CHANNEL, 0)), mosi_pin=pins[0], miso_pin=pins[1], clock_pin=pins[2], select_pin=pins[3])
    elif kind == "dht22": obj = MockDHT22() if isinstance(Device.pin_factory, MockFactory) else DHT22(pins[0])
    elif kind == "distance":
        factory = None
        if isinstance(Device.pin_factory, MockFactory):
            factory = MockFactory()
            echo = factory.pin(pins[1])
            factory.pin(pins[0], pin_class=MockTriggerPin, echo_pin=echo, echo_time=0.002)
        obj = DistanceSensor(echo=pins[1], trigger=pins[0], pin_factory=factory,
                             max_distance=float(options.get("max_distance", 4.0)), partial=True)
    elif kind == "servo": obj = Servo(pins[0], min_pulse_width=float(options.get("min_pulse_width", 0.001)), max_pulse_width=float(options.get("max_pulse_width", 0.002)))
    elif kind == "angular_servo": obj = AngularServo(pins[0], min_angle=float(options.get("min_angle", -90)), max_angle=float(options.get("max_angle", 90)))
    elif kind == "motor": obj = Motor(forward=pins[0], backward=pins[1], pwm=bool(options.get("pwm", True)))
    elif kind == "robot":
        left = Motor(forward=pins[0], backward=pins[1], pwm=bool(options.get("pwm", True)))
        right = Motor(forward=pins[2], backward=pins[3], pwm=bool(options.get("pwm", True)))
        obj = Robot(left=left, right=right)
    elif kind in {"i2c_custom", "spi_custom"}:
        obj = MockBus() if isinstance(Device.pin_factory, MockFactory) else open_bus(kind, options)
    else:
        raise ValueError(f"No factory registered for device kind: {kind}")
    return obj


def open_bus(kind: str, options: dict[str, Any]) -> Any:
    if kind == "i2c_custom":
        from smbus2 import SMBus
        return SMBus(int(options.get("bus", 1)))
    import spidev
    spi = spidev.SpiDev()
    spi.open(int(options.get("bus", 0)), int(options.get("device", 0)))
    spi.max_speed_hz = int(options.get("max_speed_hz", 500_000))
    spi.mode = int(options.get("mode", 0))
    return spi


def read_driver(kind, obj, options):
    result = {}
    if kind == "button": result.update(value=bool(obj.is_pressed), event=ids.PRESSED if obj.is_pressed else ids.RELEASED)
    elif kind == "rotary_encoder": result.update(value=int(obj.steps), steps=int(obj.steps), event=None)
    elif kind == "pir": result.update(value=bool(obj.motion_detected), event=ids.MOTION if obj.motion_detected else ids.MOTION_CLEARED)
    elif kind == "dht22": result.update(value={ids.TEMPERATURE_C: obj.temperature, ids.HUMIDITY_PERCENT: obj.humidity})
    elif kind == "distance": result.update(value=round(float(obj.distance), 3), unit="m")
    elif kind in {"servo", "angular_servo"}: result.update(value=obj.value, angle=getattr(obj, "angle", None))
    elif kind == "rgb_led": result.update(value=list(obj.value))
    elif kind == "led": result.update(value=float(obj.value), brightness=float(obj.value))
    elif kind == "light_sensor": result.update(value=float(obj.value), light=bool(obj.light_detected))
    elif kind == "mcp3008": result.update(value=float(obj.value), channel=int(obj.channel), threshold=float(options.get("threshold", 0.5)))
    elif kind == "led_board": result.update(value=list(obj.value))
    elif kind == "led_bar_graph": result.update(value=float(obj.value))
    elif kind == "led_char_display": result.update(value=str(obj.value))
    elif kind == "traffic_lights": result.update(value=[bool(obj.red.is_lit), bool(obj.amber.is_lit), bool(obj.green.is_lit)])
    elif kind in {"motor", "robot"}:
        motor_value = obj.value
        active = any(motor_value) if isinstance(motor_value, (list, tuple)) else bool(motor_value)
        result.update(value={"active": active, "state": str(obj)})
    elif kind.endswith("_custom"): result.update(value=None, bus=kind[:-7])
    else: result.update(value=bool(obj.value))
    if kind == "dht22" and isinstance(result.get("value"), dict):
        result["ports"] = {ids.TEMPERATURE_C: result["value"].get(ids.TEMPERATURE_C), ids.HUMIDITY_PERCENT: result["value"].get(ids.HUMIDITY_PERCENT)}
    elif kind == "distance":
        result["ports"] = {ids.DISTANCE_M: result.get("value")}
    elif kind == "light_sensor":
        result["ports"] = {ids.LEVEL: result.get("value")}
    elif kind == "mcp3008":
        result["ports"] = {ids.LEVEL: result.get("value"), ids.CHANNEL: result.get(ids.CHANNEL)}
    return result


def invoke_special(manager, device_id, action):
    if action not in {ids.SERVO_UP, ids.SERVO_DOWN, ids.SERVO_MIN, ids.SERVO_MID, ids.SERVO_MAX,
                      ids.BRIGHTNESS_UP, ids.BRIGHTNESS_DOWN, ids.HUE_UP, ids.HUE_DOWN}:
        return None
    before = manager.describe(device_id)
    if action in {ids.SERVO_UP, ids.SERVO_DOWN}:
        current = before.get("value")
        position = float(current) if current is not None else 0.0
        position += 0.1 if action == ids.SERVO_UP else -0.1
        return manager.set_servo(device_id, max(-1.0, min(1.0, position)))
    if action in {ids.SERVO_MIN, ids.SERVO_MID, ids.SERVO_MAX}:
        return manager.set_servo(device_id, {ids.SERVO_MIN: -1.0, ids.SERVO_MID: 0.0, ids.SERVO_MAX: 1.0}[action])
    if action in {ids.BRIGHTNESS_UP, ids.BRIGHTNESS_DOWN}:
        current = float(before.get("brightness", 0.0) or 0.0)
        step = 0.05 if action == ids.BRIGHTNESS_UP else -0.05
        return manager.set_brightness(device_id, max(0.0, min(1.0, current + step)))
    if action in {ids.HUE_UP, ids.HUE_DOWN}:
        red, green, blue = before.get("value") or [0.0, 0.0, 0.0]
        hue, saturation, brightness = colorsys.rgb_to_hsv(float(red), float(green), float(blue))
        hue = (hue + (1 / 360 if action == ids.HUE_UP else -1 / 360)) % 1.0
        return manager.set_rgb(device_id, list(colorsys.hsv_to_rgb(hue, saturation or 1.0, brightness or 1.0)))


def invoke_driver(kind, obj, options, mock, name, parameters):
    if name == "_simulate":
        if not mock or kind not in {"button", "pir"}:
            raise ValueError("Button and motion simulation requires mock GPIO")
        high = parameters[ids.PRESSED] != (kind == "button" and options.get("pull_up", True))
        obj.pin.drive_high() if high else obj.pin.drive_low()
    elif name in {ids.READ_REGISTER, ids.WRITE_REGISTER, ids.TRANSFER_REGISTER}:
        register, value = parameters["register"], parameters.get("value")
        if name == ids.TRANSFER_REGISTER:
            return {ids.BUS_DATA: obj.xfer2([register] + ([value] if value is not None else []))}
        address = options.get("address", 0x48)
        if name == ids.READ_REGISTER:
            return {ids.BUS_DATA: obj.read_i2c_block_data(address, register, parameters["length"])}
        obj.write_byte_data(address, register, value)
        return {ids.BUS_WRITTEN: value}
    elif name in {ids.ON, ids.OFF, ids.TOGGLE, "_power"}:
        current = obj.value
        active = any(current) if isinstance(current, (tuple, list)) else bool(current)
        enabled = parameters["enabled"] if name == "_power" else (not active if name == ids.TOGGLE else name == ids.ON)
        if kind in {"motor", "robot"}:
            obj.forward() if enabled else obj.stop()
        else:
            obj.on() if enabled else obj.off()
    elif name == ids.SET_BRIGHTNESS:
        obj.value = parameters["brightness"]
    elif name in {ids.BRIGHTNESS_UP, ids.BRIGHTNESS_DOWN}:
        step = 0.05 if name == ids.BRIGHTNESS_UP else -0.05
        obj.value = max(0.0, min(1.0, obj.value + step))
    elif name in {ids.SERVO_UP, ids.SERVO_DOWN}:
        step = 0.1 if name == ids.SERVO_UP else -0.1
        obj.value = max(-1.0, min(1.0, (obj.value or 0.0) + step))
    elif name in {ids.SERVO_MIN, ids.SERVO_MID, ids.SERVO_MAX, ids.SET_POSITION}:
        obj.value = parameters["position"] if name == ids.SET_POSITION else {ids.SERVO_MIN: -1.0, ids.SERVO_MID: 0.0, ids.SERVO_MAX: 1.0}[name]
    elif name in {ids.HUE_UP, ids.HUE_DOWN}:
        hue, saturation, brightness = colorsys.rgb_to_hsv(*obj.value)
        hue = (hue + (1 if name == ids.HUE_UP else -1) / 360) % 1.0
        obj.value = colorsys.hsv_to_rgb(hue, saturation or 1.0, brightness or 1.0)
    elif name == ids.SET_COLOR:
        obj.value = hex_rgb_channels(parameters["color"])
    elif name == "_rgb":
        obj.value = rgb_channels(parameters["value"])
    elif name == ids.WRITE_TEXT:
        text = parameters["text"]
        if len(text) != 1:
            raise ValueError("A GPIO Zero LEDCharDisplay can show one character at a time")
        obj.value = text.upper()
    elif name in {ids.FORWARD, ids.BACKWARD, ids.REVERSE, ids.LEFT, ids.RIGHT, ids.STOP}:
        getattr(obj, name)()
    else:
        raise ValueError(f"Unsupported {kind} action: {name}")
    return None


class MockBus:
    def __init__(self):
        self.registers = {}

    def xfer2(self, values):
        return list(values)

    def read_i2c_block_data(self, address, register, length):
        return [self.registers.get((address, (register + offset) % 256), 0) for offset in range(length)]

    def write_byte_data(self, address, register, value):
        self.registers[address, register] = value


class MockDHT22:
    temperature = 22.0
    humidity = 50.0


class DHT22:
    def __init__(self, pin):
        import adafruit_dht
        import board

        self.sensor = adafruit_dht.DHT22(getattr(board, f"D{pin}"), use_pulseio=False)

    @property
    def temperature(self):
        return self.sensor.temperature

    @property
    def humidity(self):
        return self.sensor.humidity

    def close(self):
        self.sensor.exit()
