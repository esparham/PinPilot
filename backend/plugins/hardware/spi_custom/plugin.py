"""Built-in PinPilot device plugin: Custom SPI device."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole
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
            {
                'default': 0,
                'label': 'SPI bus',
                'min': 0,
                'name': 'bus',
                'type': FieldType.INTEGER
            },
            {
                'default': 0,
                'label': 'Chip select',
                'min': 0,
                'name': 'device',
                'type': FieldType.INTEGER
            }
        ),
        pin_constraints={'fixed_bcm': [10, 9, 11, 8]},
        factory=factory_for('spi_custom'),
    ),),
)
