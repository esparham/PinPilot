"""Built-in PinPilot device plugin: Custom I²C device."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, option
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
            option('bus', 'I²C bus', FieldType.INTEGER, 1, min=0),
            option('address', '7-bit address', FieldType.INTEGER, 72, min=3, max=119),
        ),
        pin_constraints={'fixed_bcm': [2, 3]},
        factory=factory_for('i2c_custom'),
    ),),
)
