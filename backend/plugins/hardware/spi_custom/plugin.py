"""Built-in PinPilot device plugin: Custom SPI device."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, option
from backend.plugins.gpiozero_factory import factory_for

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-spi_custom',
    name='Custom SPI device',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='spi_custom',
        name='Custom SPI device',
        direction=DeviceDirection.BUS,
        interface=DeviceInterface.SPI,
        pins=4,
        description='Standard SPI0 MOSI/MISO/SCLK/CE0 route.',
        pin_roles=(PinRole.SPI_MOSI, PinRole.SPI_MISO, PinRole.SPI_SCLK, PinRole.SPI_CE0),
        options_schema=(
            option('bus', 'SPI bus', FieldType.INTEGER, 0, min=0),
            option('device', 'Chip select', FieldType.INTEGER, 0, min=0),
            option('max_speed_hz', 'Maximum clock speed (Hz)', FieldType.INTEGER, 500_000, min=1),
            option('mode', 'SPI mode', FieldType.INTEGER, 0, min=0, max=3),
        ),
        pin_constraints={'fixed_bcm': [10, 9, 11, 8]},
        factory=factory_for('spi_custom'),
    ),),
)
