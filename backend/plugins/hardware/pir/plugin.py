"""Built-in PinPilot device plugin: PIR motion sensor."""
from backend.plugins import gpio_identifiers as ids
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, PinRole, action, event, option
from backend.plugins.gpiozero_factory import factory_for

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-pir',
    name='PIR motion sensor',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='pir',
        name='PIR motion sensor',
        direction=DeviceDirection.INPUT,
        interface=DeviceInterface.GPIO,
        pins=1,
        description='Digital motion output.',
        pin_roles=(PinRole.DIGITAL,),
        options_schema=(),
        pin_constraints={},
        events=(event(ids.MOTION, 'Motion detected'), event(ids.MOTION_CLEARED, 'Motion cleared'),),
        factory=factory_for('pir'),
    ),),
)
