class Message:
    def __init__(self, options, context):
        self.options = options
        self.context = context

    def run(self, name, parameters):
        message = self.options["message"]
        if self.options.get("casing") == "uppercase":
            message = message.upper()
        if self.options.get("ending") == "exclamation":
            message += "!"
        result = {"message": message}
        self.context.publish(result)
        return result


def open_device(kind, options, context):
    return Message(options, context)
