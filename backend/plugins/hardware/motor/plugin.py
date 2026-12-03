"""Built-in PinPilot device plugin: DC motor driver."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, action, event, option
from backend.plugins.gpiozero_factory import factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-motor',
    name='DC motor driver',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='motor',
        name='DC motor driver',
        direction=DeviceDirection.OUTPUT,
        interface=DeviceInterface.GPIO,
        pins=2,
        description='H-bridge inputs; never connect a motor directly to GPIO.',
        pin_roles=(PinRole.DIGITAL, PinRole.DIGITAL),
        options_schema=(
            {
                'default': True,
                'label': 'PWM speed control',
                'name': 'pwm',
                'type': FieldType.BOOLEAN
            },
        ),
        pin_constraints={},
        actions=(action(ids.FORWARD, 'Forward'), action(ids.BACKWARD, 'Backward'), action(ids.REVERSE, 'Reverse'), action(ids.STOP, 'Stop'),),
        factory=factory_for('motor'),
    ),),
)
