import { readFileSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { pathToFileURL } from 'node:url'

const [source, resultFile, errorFile, maxResultChars] = process.argv.slice(2)
const sourceUrl = pathToFileURL(source)
globalThis.require = createRequire(sourceUrl)

try {
  const input = JSON.parse(readFileSync(0, 'utf8'))
  const script = await import(sourceUrl)
  const result = await script.__pinpilotRun(input)
  const json = JSON.stringify(result)
  if (json === undefined) throw new Error('run(input) did not return a JSON object.')
  if (json.length > Number(maxResultChars)) throw new Error('Script output exceeds 256,000 characters.')
  writeFileSync(resultFile, json, 'utf8')
  process.exit(0)
} catch (error) {
  writeFileSync(errorFile, String(error?.message ?? error).slice(0, 1000), 'utf8')
  process.exit(1)
}
