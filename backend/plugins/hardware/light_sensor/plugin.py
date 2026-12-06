"""Built-in PinPilot device plugin: Light sensor (LDR + RC)."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, event, option, output
from backend.plugins.gpiozero_factory import DEFAULT_LIGHT_CHARGE_TIME, factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-light_sensor',
    name='Light sensor (LDR + RC)',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='light_sensor',
        name='Light sensor (LDR + RC)',
        direction=DeviceDirection.SENSOR,
        interface=DeviceInterface.GPIO,
        pins=1,
        description='GPIO Zero LightSensor; requires an LDR/capacitor RC circuit.',
        pin_roles=(PinRole.DIGITAL,),
        options_schema=(
            option('threshold', 'Light threshold', FieldType.NUMBER, 0.1, min=0, max=1),
            option('charge_time_limit', 'Charge time limit (seconds)', FieldType.NUMBER, DEFAULT_LIGHT_CHARGE_TIME, min=0.001),
            option('queue_len', 'Samples to average', FieldType.INTEGER, 5, min=1),
        ),
        pin_constraints={},
        events=(event(ids.DARK, 'Dark'), event(ids.LIGHT, 'Light'),),
        outputs=(output(ids.LEVEL, 'Light level', FieldType.NUMBER, 'ratio'),),
        poll_interval_ms=1000,
        factory=factory_for('light_sensor'),
    ),)
)
