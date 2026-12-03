"""Publish the latest value sent to a Result Viewer by an automation."""

from backend.plugins.base import DeviceDefinition, DeviceDirection, DeviceInterface, DevicePlugin, FieldSpec, FieldType, action, output

VALUE_NAME = "value"


VALUE: FieldSpec = {**output(VALUE_NAME, "Latest result", FieldType.JSON), "nullable": True}


class ResultViewer:
    def __init__(self, *, pins, options, on_event):
        pass

    def pinpilot_action(self, name, parameters):
        return {VALUE_NAME: parameters[VALUE_NAME]}


def preview(kind, options):
    return {}


PLUGIN = DevicePlugin(
    plugin_id="pinpilot-result-viewer",
    name="Result Viewer",
    version="1.1.0",
    devices=(DeviceDefinition(
        kind="result_viewer",
        name="Result Viewer",
        direction=DeviceDirection.SOURCE,
        interface=DeviceInterface.VIRTUAL,
        pins=0,
        description="Publish the latest value sent by a live automation and show it in the step result and run history.",
        actions=({
            **action("show_result", "Show result", (
                {"name": VALUE_NAME, "label": "Output to show", "type": FieldType.JSON, "nullable": True, "raw_text": True},
            )),
            "result": [VALUE],
            "inspection_only": True,
            "publish_result": True,
        },),
        outputs=(VALUE,),
        poll_interval_ms=0,
        factory=ResultViewer,
    ),),
)
