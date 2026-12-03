"""Built-in PinPilot device plugin: Traffic lights (red / amber / green)."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, PinRole, action, event, option
from backend.plugins.gpiozero_factory import factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-traffic_lights',
    name='Traffic lights (red / amber / green)',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='traffic_lights',
        name='Traffic lights (red / amber / green)',
        direction=DeviceDirection.OUTPUT,
        interface=DeviceInterface.GPIO,
        pins=3,
        description='Three GPIO LEDs driven as a traffic-light assembly.',
        pin_roles=(PinRole.DIGITAL, PinRole.DIGITAL, PinRole.DIGITAL),
        options_schema=(), pin_constraints={},
        actions=(action(ids.ON, 'Turn on'), action(ids.OFF, 'Turn off'), action(ids.TOGGLE, 'Toggle'),),
        factory=factory_for('traffic_lights'),
    ),),
)
