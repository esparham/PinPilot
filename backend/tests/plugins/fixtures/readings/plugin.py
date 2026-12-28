class Readings:
    def __init__(self, context):
        self.context = context

    def run(self, name, parameters):
        if name == "send":
            self.context.emit(parameters["event"], {"label": parameters["label"]})
            return {}
        if name == "read":
            result = {"value": 0, "label": "ready"}
            self.context.publish(result)
            return result
        raise ValueError(f"Unknown action: {name}")


def open_device(kind, options, context):
    return Readings(context)
