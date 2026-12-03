"""Built-in PinPilot device plugin: HC-SR04 distance sensor."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, output
from backend.plugins.gpiozero_factory import factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-distance',
    name='HC-SR04 distance sensor',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='distance',
        name='HC-SR04 distance sensor',
        direction=DeviceDirection.SENSOR,
        interface=DeviceInterface.GPIO,
        pins=2,
        description='Ultrasonic trigger and echo; use a voltage divider on 5V echo.',
        pin_roles=(PinRole.DIGITAL, PinRole.DIGITAL),
        options_schema=(
            {
                'default': 4,
                'label': 'Maximum distance (m)',
                'max': 20,
                'min': 0.1,
                'name': 'max_distance',
                'type': FieldType.NUMBER
            },
        ),
        pin_constraints={},
        outputs=(output(ids.DISTANCE_M, 'Distance', FieldType.NUMBER, 'm'),),
        poll_interval_ms=1000,
        factory=factory_for('distance'),
    ),),
)
