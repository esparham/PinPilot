from plugin_generated import run_action


class Message:
    def __init__(self, kind, options, context):
        self.kind = kind
        self.options = options
        self.context = context

    def run(self, name, parameters):
        return run_action(self, self.kind, name, parameters)

    def action_read(self, parameters):
        result = {"message": self.options["message"]}
        self.context.publish(result)
        return result


def open_device(kind, options, context):
    return Message(kind, options, context)
