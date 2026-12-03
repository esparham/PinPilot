class Message:
    def __init__(self, options, context):
        self.options = options
        self.context = context

    def invoke(self, name, parameters):
        result = {"message": self.options["message"]}
        self.context.publish(result)
        return result


def open_device(kind, options, context):
    return Message(options, context)
