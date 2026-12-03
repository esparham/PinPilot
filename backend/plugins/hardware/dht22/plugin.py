"""Built-in PinPilot device plugin: DHT22 temperature/humidity."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, output
from backend.plugins.gpiozero_factory import factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-dht22',
    name='DHT22 temperature/humidity',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='dht22',
        name='DHT22 temperature/humidity',
        direction=DeviceDirection.SENSOR,
        interface=DeviceInterface.GPIO,
        pins=1,
        description='Single-wire timing based digital sensor.',
        pin_roles=(PinRole.DIGITAL,),
        options_schema=(),
        pin_constraints={},
        outputs=(output(ids.TEMPERATURE_C, 'Temperature', FieldType.NUMBER, '°C'), output(ids.HUMIDITY_PERCENT, 'Humidity', FieldType.NUMBER, '%'),),
        poll_interval_ms=2000,
        factory=factory_for('dht22'),
    ),),
)
