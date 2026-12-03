"""Built-in PinPilot device plugin: Custom I²C device."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole
from backend.plugins.gpiozero_factory import factory_for

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-i2c_custom',
    name='Custom I²C device',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='i2c_custom',
        name='Custom I²C device',
        direction=DeviceDirection.BUS,
        interface=DeviceInterface.I2C,
        pins=2,
        description='Configure an I²C address and issue register reads/writes.',
        pin_roles=(PinRole.I2C_SDA, PinRole.I2C_SCL),
        options_schema=(
            {
                'default': 1,
                'label': 'I²C bus',
                'min': 0,
                'name': 'bus',
                'type': FieldType.INTEGER
            },
            {
                'default': 72,
                'label': '7-bit address',
                'max': 119,
                'min': 3,
                'name': 'address',
                'type': FieldType.INTEGER
            }),
        pin_constraints={'fixed_bcm': [2, 3]},
        factory=factory_for('i2c_custom'),
    ),),
)
