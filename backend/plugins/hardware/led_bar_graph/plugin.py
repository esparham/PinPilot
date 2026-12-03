"""Built-in PinPilot device plugin: LED bar graph (5 LEDs)."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, action, event, option
from backend.plugins.gpiozero_factory import factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-led_bar_graph',
    name='LED bar graph (5 LEDs)',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='led_bar_graph',
        name='LED bar graph (5 LEDs)',
        direction=DeviceDirection.OUTPUT,
        interface=DeviceInterface.GPIO,
        pins=5,
        description='Five-segment LED bar graph.',
        pin_roles=(PinRole.DIGITAL, PinRole.DIGITAL, PinRole.DIGITAL, PinRole.DIGITAL, PinRole.DIGITAL),
        options_schema=(
            {
                'default': True,
                'label': 'PWM brightness',
                'name': 'pwm',
                'type': FieldType.BOOLEAN
            },
        ),
        pin_constraints={},
        actions=(action(ids.ON, 'Turn on'), action(ids.OFF, 'Turn off'), action(ids.TOGGLE, 'Toggle'),),
        factory=factory_for('led_bar_graph'),
    ),),
)
