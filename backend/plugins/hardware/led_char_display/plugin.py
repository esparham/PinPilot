"""Built-in PinPilot device plugin: Seven-segment character display."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, action, event, option
from backend.plugins.gpiozero_factory import factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-led_char_display',
    name='Seven-segment character display',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='led_char_display',
        name='Seven-segment character display',
        direction=DeviceDirection.OUTPUT,
        interface=DeviceInterface.GPIO,
        pins=8,
        description='Seven segment pins plus decimal point.',
        pin_roles=(PinRole.DIGITAL, PinRole.DIGITAL, PinRole.DIGITAL, PinRole.DIGITAL,
                   PinRole.DIGITAL, PinRole.DIGITAL, PinRole.DIGITAL, PinRole.DIGITAL),
        options_schema=(
            option('active_high', 'Active high', FieldType.BOOLEAN, True,
                   help='Enable for common cathode. Disable for common anode.'),
        ),
        pin_constraints={},
        actions=(action(ids.WRITE_TEXT, 'Display character', (option('text', 'Character', FieldType.TEXT, 'A'),)),),
        factory=factory_for('led_char_display'),
    ),),
)
