// This function runs inside the same sandbox as custom panels.
export function generatedPanel(device: any, mode: 'setup' | 'live' | 'source') {
  const { Vue: { createApp, h, reactive }, AppButton, AppSelect, AppText, onPanelMessage, sendPanelMessage } = (window as any).PinPilotUI
  const options = reactive({} as any)
  const state = reactive({ ports: {}, history: [], busy: false, error: '' } as any)
  function fields(schema: any[], model: any): any[] {
    return schema.filter(field => !field.hidden && (!field.show_if || model[field.show_if.field] === field.show_if.equals)).map(field => {
      const value = model[field.name] ?? field.default
      const set = (value: any) => { model[field.name] = value; if (mode === 'setup') sendPanelMessage('draft', { options: JSON.parse(JSON.stringify(options)) }) }
      if (field.type === 'object' && field.fields) {
        model[field.name] ??= value || {}
        return h('fieldset', [h('legend', field.label || field.name), ...fields(field.fields, model[field.name])])
      }
      if (field.type === 'array' && field.items) {
        model[field.name] ??= value || []
        return h('fieldset', [h('legend', field.label || field.name), ...model[field.name].map((item: any, index: number) => h('div', [...fields([{ ...field.items, name: String(index) }], model[field.name]), h(AppButton, { onClick: () => model[field.name].splice(index, 1) }, () => 'Remove')])), h(AppButton, { onClick: () => model[field.name].push(field.items.default ?? '') }, () => 'Add item')])
      }
      const input = field.options?.length ? h(AppSelect, { label: field.label || field.name, modelValue: String(field.options.findIndex((choice: any) => choice.value === value)), options: field.options.map((choice: any, index: number) => ({ value: String(index), label: choice.label })), 'onUpdate:modelValue': (index: string) => set(field.options[Number(index)].value) })
        : ['object', 'array', 'json'].includes(field.type) || field.multiline ? h('textarea', { class: 'field-control', value: typeof value === 'string' ? value : JSON.stringify(value ?? null, null, 2), onChange: (event: any) => { try { set(field.multiline ? event.target.value : JSON.parse(event.target.value)); event.target.setCustomValidity('') } catch { event.target.setCustomValidity('Enter valid JSON') } } })
        : h('input', { class: 'field-control', type: field.type === 'boolean' ? 'checkbox' : field.type === 'secret' ? 'password' : ['integer', 'number'].includes(field.type) ? 'number' : 'text', value, checked: value === true, required: field.required, min: field.min, max: field.max, step: field.type === 'integer' ? 1 : 'any', onInput: (event: any) => set(field.type === 'boolean' ? event.target.checked : ['integer','number'].includes(field.type) ? event.target.valueAsNumber : event.target.value) })
      return h('label', { class: 'field-label' }, [field.label || field.name, input, field.help ? h('small', field.help) : null])
    })
  }
  onPanelMessage((message: any) => {
    if (message.type === 'init') {
      for (const field of device.options || device.options_schema || []) {
        if (field.default !== undefined) options[field.name] = field.default
      }
      Object.assign(options, message.options)
      if (mode === 'setup') sendPanelMessage('draft', { options: JSON.parse(JSON.stringify(options)) })
    }
    if (message.type === 'state') { Object.assign(state, message.state); delete state.result }
    if (message.type === 'actionResult') {
      state.result = message.result
      state.busy = false
      if (mode === 'source') state.history = [message.result, ...state.history].slice(0, 10)
    }
    if (message.type === 'error') { state.error = String(message.message); state.busy = false }
  })
  const parameters = reactive({} as any)
  createApp({ render: () => h('section', { class: 'app-stack', style: 'padding:16px' }, [
    h(AppText, { as: 'h1', variant: 'heading' }, () => device.name + ' · ' + (mode === 'setup' ? 'Setup' : mode === 'source' ? 'Source workspace' : 'Live')),
    ...(device.hardware_interface ? [h('h2', 'Interface endpoints'), h('ul', (device.hardware_interface.endpoints || []).map((endpoint: any) => h('li', endpoint.id + ' · ' + (endpoint.capabilities || []).join(', '))))] : []),
    ...(mode === 'setup' ? [
      h('p', 'Configure this device. The host form saves these settings.'),
      ...fields(device.options || device.options_schema || [], options),
    ] : [
      h('h2', 'Latest output'),
      h('pre', JSON.stringify(state.result ?? state.ports, null, 2)),
      state.available === false ? h('p', { role: 'status' }, 'Device unavailable') : null,
      ...(device.actions || []).filter((action: any) => !action.hidden).map((action: any) => {
        parameters[action.name] ??= Object.fromEntries((action.parameters || []).filter((field: any) => field.default !== undefined).map((field: any) => [field.name, field.default]))
        return h('fieldset', [
          h('legend', action.label || action.name),
          ...fields(action.parameters || [], parameters[action.name]),
          h(AppButton, { disabled: state.busy, onClick: () => {
            state.error = ''
            state.busy = true
            sendPanelMessage('action', { action: action.name, parameters: JSON.parse(JSON.stringify(parameters[action.name])), id: action.name })
          } }, () => action.label || action.name),
        ])
      }),
      state.error ? h('p', { role: 'alert' }, state.error) : null,
      ...(mode === 'source' ? [
        h('h2', 'Recent results'),
        state.history.length ? h('ol', state.history.map((result: any) => h('li', h('pre', JSON.stringify(result, null, 2))))) : h('p', 'Run an action to see its results here. The last ten results are kept for this session.'),
      ] : []),
    ]),
  ]) }).mount('#generated')
}
