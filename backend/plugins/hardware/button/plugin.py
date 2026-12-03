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
            {
                'default': True,
                'label': 'Internal pull-up',
                'name': 'pull_up',
                'type': FieldType.BOOLEAN
            },
            {
                'default': 0.05,
                'label': 'Debounce (seconds)',
                'max': 1,
                'min': 0,
                'name': 'bounce_time',
                'type': FieldType.NUMBER
            }
        ),
        pin_constraints={},
        events=(event(ids.PRESSED, 'Pressed'), event(ids.RELEASED, 'Released'),),
        factory=factory_for('button'),
    ),),
)
