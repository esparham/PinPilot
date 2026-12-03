"""Built-in PinPilot device plugin: Light sensor (LDR + RC)."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, action, event, option, output
from backend.plugins.gpiozero_factory import factory_for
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
            {
                'default': 0.1,
                'label': 'Light threshold',
                'max': 1,
                'min': 0,
                'name': 'threshold',
                'type': FieldType.NUMBER
            },
        ),
        pin_constraints={},
        events=(event(ids.DARK, 'Dark'), event(ids.LIGHT, 'Light'),),
        outputs=(output(ids.LEVEL, 'Light level', FieldType.NUMBER, 'ratio'),),
        poll_interval_ms=1000,
        factory=factory_for('light_sensor'),
    ),)
)
