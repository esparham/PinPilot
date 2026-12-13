class RemoteButton:
    def __init__(self, context):
        if not context.access:
            raise ValueError("Select an interface supporting digital edges")
        self.context = context
        self.session = None

    def run(self, operation, parameters):
        try:
            state, = self.context.access("digital_edges", {"SW": None}).values()
        except (ValueError, RuntimeError):
            self.session = None
            raise
        session = state.get("session", 0)
        if session == self.session:
            for pressed in state["edges"]:
                self.context.emit("pressed" if pressed else "released", {"value": pressed})
        self.session = session
        result = {"value": state["pressed"]}
        self.context.publish(result)
        return result


def open_device(kind, options, context):
    return RemoteButton(context)
