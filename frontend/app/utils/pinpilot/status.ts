import type { Board, Device, DeviceStatus, StatusOutput } from '~/types/pinpilot'
import { definitionFor, exportedDevicePorts, isSource, publishedSourcePorts, rgbHex } from './devices'

type Translate = ReturnType<typeof useI18n>['t']

function formatPort(t: Translate, value: any, unit?: string): string {
  if (value === null || value === undefined) return '—'
  if (Array.isArray(value)) {
    // Summarise rather than dump: a status line is a glance, not a payload.
    const scalar = value.every(item => item === null || typeof item !== 'object')
    if (!scalar) return t('itemCount', value.length)
    const shown = value.slice(0, 3).map(item => String(item))
    return `${shown.join(', ')}${value.length > 3 ? ', …' : ''}`
  }
  if (typeof value === 'object') return t('fieldCount', Object.keys(value).length)
  const text = String(value)
  const clipped = text.length > 40 ? `${text.slice(0, 40)}…` : text
  return unit ? `${clipped} ${unit}` : clipped
}

/**
 * One-line status for any source, built from the ports it actually publishes.
 *
 * Deliberately not per-kind: a source is a plugin, so a third-party plugin with
 * no frontend changes gets a real status line. Declared outputs give the labels
 * and units; the live ports give the values. A single-output source reads as a
 * plain reading (``21.5 °C``), a multi-output source as a short list.
 */
function sourceStatusText(t: Translate, device: Device, board: Board | null): string {
  const ports = device.ports || {}
  const definition = definitionFor(board, device)
  const declared = device.configured_outputs ?? definition?.outputs ?? []
  const names = publishedSourcePorts(device).map(([name]) => name)

  // A plugin can report its own health; say so plainly rather than showing "—".
  if (device.available === false) return t('unavailableOnThisHost')
  if (device.error) return String(device.error).slice(0, 90)
  if (!names.length) {
    if (definition?.actions?.some(action => action.publish_result)) return t('waitingForFirstRun')
    return device.waiting_for_data ? t('waitingForFirstReading') : t('noPortsPublished')
  }

  if (names.length === 1) {
    const only = declared.find(output => output.name === names[0])
    const value = ports[names[0]!]
    if (value === null || value === undefined) return t('valueUnavailable', [only?.label || names[0]])
    return formatPort(t, value, only?.unit)
  }

  const shown = names.slice(0, 3).map((name) => {
    const output = declared.find(item => item.name === name)
    return `${output?.label || name}: ${formatPort(t, ports[name], output?.unit)}`
  })
  return `${shown.join(' · ')}${names.length > 3 ? t('valueMore', [names.length - 3]) : ''}`
}

const statusTranslation = { missingWarn: false, fallbackWarn: false }

export function outputStateLabel(t: Translate, status: DeviceStatus | undefined, name: string, value: unknown) {
  if (!status || typeof value !== 'boolean') return
  const entries = 'outputs' in status ? status.outputs : [status]
  const output = entries.find((entry): entry is StatusOutput => typeof entry !== 'string' && entry.output === name)
  const label = output?.labels?.[value ? 'true' : 'false']
  return label ? t(label, [], statusTranslation) : undefined
}

function formatStatusReading(t: Translate, value: unknown, output: StatusOutput, unit: string | undefined, hasMessage: boolean): string {
  if (value === undefined || value === null) return '—'
  const label = outputStateLabel(t, output, output.output, value)
  if (label) return label
  if (output.format === 'percent' && typeof value === 'number') {
    const percent = Math.round(value * 100)
    return hasMessage ? String(percent) : `${percent}%`
  }
  if (output.format === 'rgb') return rgbHex(value)
  if (output.format === 'text') return String(value)
  return formatPort(t, value, unit)
}

function configuredStatusText(t: Translate, device: Device, board: Board | null, status: DeviceStatus): string {
  const error = device.sensor_error || device.error
  if (error && !status.error) return error
  if (device.available === false) return t('unavailableOnThisHost')
  if (error && status.error) return t(status.error, [], statusTranslation)

  const entries = 'outputs' in status ? status.outputs : [status]
  const outputs = entries.map(entry => typeof entry === 'string' ? { output: entry } : entry)
  const values = outputs.map(output => device.ports?.[output.output])
  if (values.every(value => value === undefined || value === null)) {
    return t(status.waiting ?? 'waitingForFirstReading', [], statusTranslation)
  }
  const messageOptions = { ...statusTranslation, default: true }
  if ('output' in status && status.format === 'count' && status.message && typeof values[0] === 'number') {
    return t(status.message, [values[0]], messageOptions)
  }
  const declared = exportedDevicePorts(board, device)
  const readings = outputs.map((output, index) => {
    const unit = declared.find(port => port.name === output.output)?.unit
    return formatStatusReading(t, values[index], output, unit, Boolean(status.message))
  })
  return status.message ? t(status.message, readings, messageOptions) : readings.join(' · ')
}

export function statusText(t: Translate, device: Device, board: Board | null = null): string {
  const definition = definitionFor(board, device)
  const status = definition?.status ?? (device.available === false
    ? board?.devices.find(item => item.kind === device.kind)?.status
    : undefined)
  if (status) return configuredStatusText(t, device, board, status)
  if (isSource(device)) return sourceStatusText(t, device, board)
  if (device.value !== undefined) return typeof device.value === 'string' ? device.value : JSON.stringify(device.value)
  return device.error || t('ready')
}

