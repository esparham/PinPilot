"""Built-in PinPilot device plugin: Push button."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, action, event, option
from backend.plugins.gpiozero_factory import factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-button',
    name='Push button',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='button',
        name='Push button',
        direction=DeviceDirection.INPUT,
        interface=DeviceInterface.GPIO,
        pins=1,
        description='Momentary switch with software pull-up or pull-down.',
        pin_roles=(PinRole.DIGITAL,),
        options_schema=(
            option('pull_up', 'Internal pull-up', FieldType.BOOLEAN, True),
            option('bounce_time', 'Debounce (seconds)', FieldType.NUMBER, 0.05, min=0, max=1),
        ),
        pin_constraints={},
        events=(event(ids.PRESSED, 'Pressed'), event(ids.RELEASED, 'Released'),),
        factory=factory_for('button'),
    ),),
)
