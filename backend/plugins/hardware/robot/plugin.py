"""Built-in PinPilot device plugin: Two-motor robot driver."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, action, event, option
from backend.plugins.gpiozero_factory import factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-robot',
    name='Two-motor robot driver',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='robot',
        name='Two-motor robot driver',
        direction=DeviceDirection.OUTPUT,
        interface=DeviceInterface.GPIO,
        pins=4,
        description='Two H-bridge motor channels.',
        pin_roles=(PinRole.DIGITAL, PinRole.DIGITAL, PinRole.DIGITAL, PinRole.DIGITAL),
        options_schema=(
            {
                'default': True,
                'label': 'PWM speed control',
                'name': 'pwm',
                'type': FieldType.BOOLEAN
            },
        ), pin_constraints={},
        actions=(action(ids.FORWARD, 'Forward'), action(ids.BACKWARD, 'Backward'), action(ids.LEFT, 'Left'), action(ids.RIGHT, 'Right'), action(ids.STOP, 'Stop'),),
        factory=factory_for('robot'),
    ),),
)
