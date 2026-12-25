from backend.plugins.runtime.driver_runtime import source_hooks
"""Publish the latest value sent to a Result Viewer by an automation."""


VALUE_NAME = "value"


class ResultViewer:
    def __init__(self, *, pins, options, on_event):
        pass

    def pinpilot_action(self, name, parameters):
        return {VALUE_NAME: parameters[VALUE_NAME]}


def preview(kind, options):
    return {}


resolve, open_device = source_hooks(__file__, ResultViewer)
