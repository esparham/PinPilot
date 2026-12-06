"""Built-in PinPilot device plugin: Servo."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, action, event, option
from backend.plugins.gpiozero_factory import factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-servo',
    name='Servo',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='servo',
        name='Servo',
        direction=DeviceDirection.OUTPUT,
        interface=DeviceInterface.PWM_GPIO,
        pins=1,
        description='Servo signal output; use separate motor power.',
        pin_roles=(PinRole.DIGITAL,),
        options_schema=(
            option('min_pulse_width', 'Minimum pulse width (seconds)', FieldType.NUMBER, 0.001, min=0),
            option('max_pulse_width', 'Maximum pulse width (seconds)', FieldType.NUMBER, 0.002, min=0),
        ),
        pin_constraints={},
        actions=(action(ids.SERVO_UP, 'Step up'), action(ids.SERVO_DOWN, 'Step down'), action(ids.SERVO_MIN, 'Move to minimum'), action(ids.SERVO_MID, 'Move to middle'), action(ids.SERVO_MAX, 'Move to maximum'), action(ids.SET_POSITION, 'Set position', (option('position', 'Position (-1 to 1)', FieldType.NUMBER, 0, min=-1, max=1),)),),
        factory=factory_for('servo'),
    ),),
)
