export type PluginDraftFile = string | { base64: string }
export type PluginDraft = { id: string; files: Record<string, PluginDraftFile>; originalPluginId?: string }

const messageEntry = `class Message:
    def __init__(self, options, context):
        self.options = options
        self.context = context

    def run(self, name, parameters):
        result = {"message": self.options["message"]}
        self.context.publish(result)
        return result


def open_device(kind, options, context):
    return Message(options, context)
`

const gpioEntry = `class Output:
    def __init__(self, options, context):
        self.context = context
        self.output = None
        self.enabled = options["initial"]
        if not context.mock:
            from gpiozero import OutputDevice
            self.output = OutputDevice(context.pins[0], initial_value=self.enabled)
        self.context.publish(self.snapshot())

    def snapshot(self):
        return {"enabled": self.enabled}

    def run(self, name, parameters):
        self.enabled = parameters["enabled"]
        if self.output is not None:
            self.output.value = self.enabled
        result = self.snapshot()
        self.context.publish(result)
        self.context.emit("output_set", result)
        return result

    def close(self):
        if self.output is not None:
            self.output.close()


def open_device(kind, options, context):
    return Output(options, context)
`

export function pluginTemplate(hardware: boolean): PluginDraft {
  const id = Math.random().toString(36).slice(2, 10)
  const kind = hardware ? 'gpio_output' : 'message_source'
  const name = hardware ? 'GPIO output' : 'Message source'
  const output = hardware
    ? { name: 'enabled', label: 'Enabled', type: 'boolean', required: true }
    : { name: 'message', label: 'Message', type: 'text', required: true }
  const device = {
    kind: `${kind}_${id}`, name, category: hardware ? 'hardware' : 'source',
    ...(hardware ? { direction: 'output', pin_roles: ['digital_out'] } : {}),
    options: hardware
      ? [{ name: 'initial', label: 'Initial value', type: 'boolean', default: false }]
      : [{ name: 'message', label: 'Message', type: 'text', default: 'Hello from PinPilot' }],
    outputs: [output],
    ...(hardware ? { events: [{ name: 'output_set', label: 'Output set', payload: [output] }] } : {}),
    actions: [hardware
      ? { name: 'set', label: 'Set output', parameters: [{ ...output, default: true }], result: [output] }
      : { name: 'read', label: 'Read message', result: [output] }],
  }
  const manifest = {
    protocol: 2, plugin_id: `${kind.replaceAll('_', '-')}-${id}`, name, version: '1.0.0',
    author: '', author_url: '', repository_url: '', entry: 'plugin.py', devices: [device],
  }
  return {
    id,
    files: {
      'plugin.json': JSON.stringify(manifest, null, 2) + '\n',
      'plugin.py': hardware ? gpioEntry : messageEntry,
      ...(hardware ? { 'requirements.txt': 'gpiozero>=2.0,<3\n' } : {}),
    },
  }
}
