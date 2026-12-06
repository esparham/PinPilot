"""Built-in PinPilot device plugin: Buzzer."""
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldType, PinRole, action, option
from backend.plugins.gpiozero_factory import factory_for
from backend.plugins import gpio_identifiers as ids

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-buzzer',
    name='Buzzer',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='buzzer',
        name='Buzzer',
        direction=DeviceDirection.OUTPUT,
        interface=DeviceInterface.GPIO,
        pins=1,
        description='Active buzzer module.',
        pin_roles=(PinRole.DIGITAL,),
        options_schema=(
            option('active_high', 'Active high', FieldType.BOOLEAN, True),
        ),
        pin_constraints={},
        actions=(action(ids.ON, 'Turn on'), action(ids.OFF, 'Turn off'), action(ids.TOGGLE, 'Toggle'),),
        factory=factory_for('buzzer'),
    ),),
)
