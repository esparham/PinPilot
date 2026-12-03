"""Built-in PinPilot device plugin: Relay module."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, action, event, option
from backend.plugins.gpiozero_factory import factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-relay',
    name='Relay module',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='relay',
        name='Relay module',
        direction=DeviceDirection.OUTPUT,
        interface=DeviceInterface.GPIO,
        pins=1,
        description='Relay module logic input; never drive a coil directly.',
        pin_roles=(PinRole.DIGITAL,),
        options_schema=(
            {
                'default': True,
                'label': 'Active high',
                'name': 'active_high',
                'type': FieldType.BOOLEAN,
            },
        ),
        pin_constraints={},
        actions=(action(ids.ON, 'Turn on'), action(ids.OFF, 'Turn off'), action(ids.TOGGLE, 'Toggle'),),
        factory=factory_for('relay'),
    ),),
)
