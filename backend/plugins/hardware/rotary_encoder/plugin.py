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
            option('wrap', 'Wrap steps', FieldType.BOOLEAN, False),
            option('max_steps', 'Maximum steps', FieldType.INTEGER, 0, min=0),
            option('bounce_time', 'Debounce (seconds)', FieldType.NUMBER, 0.0, min=0),
            option('threshold_steps', 'Step thresholds', FieldType.JSON, [0, 0],
                   help='Enter [minimum, maximum], or one integer to use it for both thresholds.'),
        ),
        pin_constraints={},
        events=(event(ids.CLOCKWISE, 'Turned clockwise'), event(ids.COUNTERCLOCKWISE, 'Turned counterclockwise'), event(ids.ROTATED, 'Rotated'),),
        factory=factory_for('rotary_encoder'),
    ),),
)
