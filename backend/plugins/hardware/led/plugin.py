"""Built-in PinPilot device plugin: LED."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, action, event, option
from backend.plugins.gpiozero_factory import factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-led',
    name='LED',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='led',
        name='LED',
        direction=DeviceDirection.OUTPUT,
        interface=DeviceInterface.GPIO,
        pins=1,
        description='Single channel PWM LED; use a current limiting resistor.',
        pin_roles=(PinRole.SOFTWARE_PWM,),
        options_schema=(
            option('active_high', 'Active high', FieldType.BOOLEAN, True),
            {
                'default': 0,
                'label': 'Initial brightness',
                'max': 1,
                'min': 0,
                'name': 'initial_value',
                'type': FieldType.NUMBER
            },
        ),
        pin_constraints={},
        actions=(action(ids.ON, 'Turn on'), action(ids.OFF, 'Turn off'), action(ids.TOGGLE, 'Toggle'), action(ids.BRIGHTNESS_UP, 'Increase brightness'), action(ids.BRIGHTNESS_DOWN, 'Decrease brightness'), action(ids.SET_BRIGHTNESS, 'Set brightness', (option('brightness', 'Brightness', FieldType.NUMBER, 0.5, min=0, max=1),)),),
        factory=factory_for('led'),
    ),)
)
