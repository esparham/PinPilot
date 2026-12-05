"""Built-in PinPilot device plugin: RGB LED."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, action, option
from backend.plugins.gpiozero_factory import factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-rgb_led',
    name='RGB LED',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='rgb_led',
        name='RGB LED',
        direction=DeviceDirection.OUTPUT,
        interface=DeviceInterface.GPIO,
        pins=3,
        description='Common anode or cathode RGB LED.',
        pin_roles=(PinRole.SOFTWARE_PWM, PinRole.SOFTWARE_PWM, PinRole.SOFTWARE_PWM),
        options_schema=(
            option('active_high', 'Active high', FieldType.BOOLEAN, True,
                   help='Enable for a common cathode wired to ground. Disable for a common anode wired to 3.3 V.'),
            option('initial_value', 'Initial RGB values', FieldType.JSON, [0, 0, 0],
                   help='Enter three numbers between 0 and 1 in red, green, blue order.'),
        ),
        pin_constraints={},
        actions=(action(ids.ON, 'Turn on'), action(ids.OFF, 'Turn off'), action(ids.TOGGLE, 'Toggle'), action(ids.HUE_UP, 'Shift hue forward'), action(ids.HUE_DOWN, 'Shift hue backward'), action(ids.SET_COLOR, 'Set color', (option('color', 'Color (hex)', FieldType.TEXT, '#ffffff'),)),),
        factory=factory_for('rgb_led'),
    ),),
)
