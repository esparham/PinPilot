"""Built-in PinPilot device plugin: PIR motion sensor."""
from backend.plugins import gpio_identifiers as ids
from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, PinRole, event
from backend.plugins.gpiozero_factory import factory_for

PLUGIN = DevicePlugin(
    plugin_id='gpiozero-pir',
    name='Motion sensor (PIR)',
    version="2.0.0",
    devices=(DeviceDefinition(
        kind='pir',
        name='Motion sensor (PIR)',
        direction=DeviceDirection.INPUT,
        interface=DeviceInterface.GPIO,
        pins=1,
        description='Connect the PIR module’s 3.3 V-compatible OUT to the selected GPIO and GND to Pi ground. Use the supply voltage specified by the module.',
        pin_roles=(PinRole.DIGITAL,),
        options_schema=(),
        pin_constraints={},
        events=(event(ids.MOTION, 'Motion detected'), event(ids.MOTION_CLEARED, 'Motion cleared')),
        factory=factory_for('pir'),
    ),),
)
