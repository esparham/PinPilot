class AnalogInput:
    def __init__(self, options, context):
        if not context.access:
            raise ValueError("Connect this sensor through an analog hardware interface")
        self.context = context
        self.threshold = options["threshold"]
        self.above = None

    def run(self, operation, inputs):
        try:
            reading, = self.context.access("analog_read", {"OUT": None}).values()
        except (ValueError, RuntimeError):
            self.above = None
            raise
        state = {"level": reading}
        self.context.publish(state)
        above = reading >= self.threshold
        if self.above is not None and above != self.above:
            self.context.emit("above" if above else "below", state)
        self.above = above
        return state


def open_device(kind, options, context):
    return AnalogInput(options, context)
