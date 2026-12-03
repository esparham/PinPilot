"""Built-in PinPilot device plugin: Angular servo."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, action, event, option
from backend.plugins.gpiozero_factory import factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-angular_servo',
    name='Angular servo',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='angular_servo',
        name='Angular servo',
        direction=DeviceDirection.OUTPUT,
        interface=DeviceInterface.PWM_GPIO,
        pins=1,
        description='Angular servo; configurable angle limits.',
        pin_roles=(PinRole.DIGITAL,),
        options_schema=(
            {
                'default': -90,
                'label': 'Minimum angle',
                'name': 'min_angle',
                'type': FieldType.NUMBER
            },
            {
                'default': 90,
                'label': 'Maximum angle',
                'name': 'max_angle',
                'type': FieldType.NUMBER
            }
        ),
        pin_constraints={},
        actions=(action(ids.SERVO_UP, 'Step up'), action(ids.SERVO_DOWN, 'Step down'), action(ids.SERVO_MIN, 'Move to minimum'), action(ids.SERVO_MID, 'Move to middle'), action(ids.SERVO_MAX, 'Move to maximum'), action(ids.SET_POSITION, 'Set position', (option('position', 'Position (-1 to 1)', FieldType.NUMBER, 0, min=-1, max=1),)),),
        factory=factory_for('angular_servo'),
    ),),
)
