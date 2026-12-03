"""Built-in PinPilot device plugin: Rotary encoder (KY-040)."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, action, event, option
from backend.plugins.gpiozero_factory import factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-rotary_encoder',
    name='Rotary encoder (KY-040)',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='rotary_encoder',
        name='Rotary encoder (KY-040)',
        direction=DeviceDirection.INPUT,
        interface=DeviceInterface.GPIO,
        pins=2,
        description='Quadrature encoder; connect CLK and DT to GPIO inputs.',
        pin_roles=(PinRole.DIGITAL, PinRole.DIGITAL),
        options_schema=(
            {
                'default': False,
                'label': 'Wrap steps',
                'name': 'wrap',
                'type': FieldType.BOOLEAN,
            },
            {
                'default': 0,
                'label': 'Maximum steps',
                'min': 0,
                'name': 'max_steps',
                'type': FieldType.INTEGER,
            }
        ),
        pin_constraints={},
        events=(event(ids.CLOCKWISE, 'Turned clockwise'), event(ids.COUNTERCLOCKWISE, 'Turned counterclockwise'), event(ids.ROTATED, 'Rotated'),),
        factory=factory_for('rotary_encoder'),
    ),),
)
