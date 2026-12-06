"""Built-in PinPilot device plugin: Analog input (MCP3008)."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, action, event, option, output
from backend.plugins.gpiozero_factory import factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-mcp3008',
    name='Analog input (MCP3008)',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='mcp3008',
        name='Analog input (MCP3008)',
        direction=DeviceDirection.SENSOR,
        interface=DeviceInterface.SPI,
        pins=4,
        description='SPI ADC; fixed SPI0 route and channel 0–7.',
        pin_roles=(PinRole.SPI_MOSI, PinRole.SPI_MISO, PinRole.SPI_SCLK, PinRole.SPI_CE0),
        options_schema=(
            option(ids.CHANNEL, 'ADC channel', FieldType.INTEGER, 0, min=0, max=7),
            option('threshold', 'Automation threshold', FieldType.NUMBER, 0.5, min=0, max=1),
        ),
        pin_constraints={'fixed_bcm': [10, 9, 11, 8]},
        events=(event(ids.ABOVE_THRESHOLD, 'Value above threshold'), event(ids.BELOW_THRESHOLD, 'Value below threshold'),),
        outputs=(output(ids.LEVEL, 'Analog level', FieldType.NUMBER, 'ratio'), output(ids.CHANNEL, 'Channel', FieldType.INTEGER),),
        poll_interval_ms=1000,
        factory=factory_for('mcp3008'),
    ),),
)
