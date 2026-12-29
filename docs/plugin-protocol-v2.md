# PinPilot plugin protocol v2

A hardware or data source plugin is a Python package with a JSON device contract. A device's category controls where users find it. Both categories can publish state, emit events, and accept actions. A manual run and a workflow step invoke the same action. Automations owns recurring execution through Schedule triggers.

Packages written for the earlier protocol 2 contract need to rename their `invoke` hook to `run` and remove polling settings and hooks. Open the original ZIP with **Import ZIP** in the [PinPilot extension for VS Code](../vscode-extension/README.md) to update the package.

For a standalone plugin repository with behavior tests and a release workflow,
start with the [plugin starter](examples/plugin-starter/). Run `python -m tests`
before pushing or use **PinPilot: Run Plugin Tests** from the
[VS Code extension](../vscode-extension/README.md#run-plugin-behavior-tests).

## Build and install

Start from [the message template](examples/plugin-v2). Put `plugin.json` and the entry point at the archive root. Choose unique, stable values for `plugin_id` and device `kind`. In **Plugins → Installed**, upload the resulting `.pinpilot.zip` file.

```sh
cd docs/examples/plugin-v2
zip -r /tmp/example-message.pinpilot.zip plugin.json plugin.py web
cd ../../..
python -m backend.plugins.validate_package /tmp/example-message.pinpilot.zip
```

Add `--check-runtime` to install the archive's optional `requirements.txt` into a temporary virtual environment and import the trusted entry point. PinPilot uses a separate virtual environment for each installed package and a shared worker for instances of that package. Python runs as the PinPilot service user and can access the files, network, and peripherals available to that account. OS drivers and device permissions are managed on the host.

All shipped hardware and data source plugins run through v2 workers. Their existing device kinds, pin settings, HTTP mappings, stock controls, and automation connections carry over. The built-in HTTP source exposes **Send request completed** with its configured outputs. Built-in I²C and SPI tools also expose typed register actions and completion events. I²C instances can share the standard bus at distinct addresses.

Install DHT11 / DHT22 from **Plugins → Marketplace**. The plugin uses the Adafruit CircuitPython DHT driver on Linux. Choose DHT11 or DHT22 in the device's **Sensor model** setting. Saved devices with no model setting default to DHT22. Mock mode supplies fixed readings for development. [Adafruit DHT documentation](https://docs.circuitpython.org/projects/dht/en/latest/)

PinPilot installs third-party plugins as v2 ZIP packages. Devices using retired single-file plugins need a v2 package that exposes the same device kind and accepts their saved options. Replacing a v2 package preserves IDs and validates saved device configurations. The host validates the candidate before swapping device instances. If opening a candidate instance fails, it reopens the previous package's instances with their saved settings.

## Descriptor

| Field | Meaning |
| --- | --- |
| `protocol` | Integer `2` |
| `plugin_id`, `name`, `version` | Stable identity, display name, package version |
| `requires_pinpilot` | Optional host version constraint, for example `">=0.2.0,<1.0"` or `"==0.2.0"`. Uses PEP 440 version specifiers. |
| `bundled_update` | Opt into official Marketplace distribution as an update to a bundled plugin. Requires `requires_pinpilot` and an installed host with a bundled recovery copy. |
| `author`, `author_url`, `repository_url` | Optional author credit, author page, and project repository. The URLs use HTTPS. Plugin Details displays these values as supplied by the package. |
| `entry` | Relative path to a Python module |
| `downloads` | Optional package-level map from download filenames to files relative to `downloads/` |
| `devices` | Device declarations |
| Device `kind`, `name`, `category` | Stable lowercase identifier, label, and `hardware` or `source` |
| Device `runtime_kind` | Optional name passed to the Python `open_device`, `resolve`, and `preview` hooks. Defaults to `kind`. The plugin editor uses it when giving a copied device a new catalog kind. |
| `direction` | For a hardware device, one of `input`, `output`, `sensor`, `bus`, `source`, or `bidirectional`. Defaults to `bidirectional`. A source category always uses `source`. |
| `interface` | Optional string such as `gpio`, `pwm_gpio`, `i2c`, `spi`, or `virtual`. Defaults to `gpio` for devices with pin roles and `virtual` otherwise. Custom labels are also accepted. |
| `pin_roles` | Ordered roles for GPIO selected by the user |
| `pin_ui` | Optional pin-picker labels, hint, and warnings |
| `setup_help` | Optional instructions displayed above the hardware setup fields |
| `resources` | Extra, configuration-dependent resource claims |
| `options`, `outputs` | Arrays of field declarations |
| `status` | Optional status display driven by one or more published outputs |
| `actions` | Named commands with `label`, optional `parameters`, optional `result`, and optional `sample_interval_ms` on a measurement action |
| `controls` | Optional Hardware card controls bound to declared actions and outputs |
| `events` | Named occurrences with `label` and optional `payload` |
| `preview`, `panels` | Enable the generated preview button and optionally set HTML paths relative to `web/`: `setup` and `source` for data sources; `setup` and `live` for hardware |

PinPilot checks `requires_pinpilot` before installing plugin dependencies and whenever the service starts. A failed check during an update leaves the previous plugin active. A failed check at startup leaves the plugin and its device settings on disk. A compatible package or host version lets the devices load again.

Plugins may omit the field to support any host version. Development packages built by the Debian CI compare as pre-releases below stable releases. A constraint must explicitly opt in to pre-releases to match them. Authors can validate a package targeting a different host version in the VS Code extension or with the validation CLI, and export it from the extension. Running it locally requires a matching host version.

Marketplace catalog entries can include the same `requires_pinpilot` value to show incompatibility before download. PinPilot checks the archive's requirement even when the catalog omits it.

Hardware devices can declare `setup_help` with a `title`, `description`, and optional `links`. Each link has a `label` and either an HTTPS `url` or a `download` matching a filename in the package-level `downloads` map. Titles, descriptions, and link labels accept plain text or a map of locale codes to text with an `en` fallback. Downloads require sign-in and are served as attachments.

Use `setup_help.actions` to add buttons to the generated hardware form. Each entry has a `name` matching a hidden action with no parameters or sampling interval, a `label`, and a `confirm` explanation. The label and confirmation support the same localization format as setup links. After confirmation PinPilot saves the form, then calls the plugin's `run(operation, inputs)` with the saved configuration already loaded. These actions run only through the manual device action API. Set `timeout_seconds` on an action to override the worker response timeout, up to 60 seconds.

Fields have a stable `name` and a `type` of `boolean`, `integer`, `number`, `text`, `string`, `array`, `object`, `json`, or `secret`. They can have a `label`, `help`, `default`, `required`, `nullable`, numeric `min` and `max`, choices in `options` as `{value,label}`, and `show_if` as `{field,equals}` for a sibling field. Use `fields` for an object group and `items` for an array's item schema. Saved secret options are omitted from public configuration. Leaving a secret blank in the generated edit form preserves its saved value.

An event can set `"sample_from_outputs": true` when its payload matches the device's latest published outputs by field name. The workflow editor uses those readings as a draft sample when no sample was captured or entered. It omits null readings for non-nullable event fields.

When a draft test supplies no explicit sample, PinPilot first tries the most recent non-empty payload it received for that device and event, then uses a current reading if the editor supplies one. It keeps a bounded set of redacted samples in memory until the service restarts. Published runs use the payload of the event that triggered the run.

An output can declare `"history_mode": "published"` to record individual readings. Outputs default to `"sampled"` and keep the interval control. Set the mode on each output in the manifest or in the outputs returned by `resolve()`.

To display a particular reading in the device list, set `status.output` to the name of a visible, non-secret output. PinPilot displays its live value and declared unit. For a boolean output, `labels` can supply text for either state.

```json
"status": {
  "output": "motion",
  "labels": { "true": "Motion detected", "false": "No motion" }
}
```

Use `status.outputs` in place of `status.output` to display several readings together, in manifest order. Each list entry can be an output name or an object with `output` and optional `labels` or `format`.

```json
"status": {
  "outputs": ["temperature_c", "humidity_percent"]
}
```

PinPilot joins the readings with ` · ` by default. A `message` can lay them out using placeholders such as `{0}` and `{1}` in display order. A missing reading shows a dash when another reading is available. If every selected reading is missing, PinPilot shows the waiting label, which you can override with `waiting`.

Optional formats include `percent` for a 0–1 reading, `rgb` for three 0–1 color channels, and `text` for a plain string without the declared unit. A single-output status also supports `count` for pluralizing a message. A percent message receives the rounded number and supplies its own percent sign. PinPilot displays device errors and unavailability before readings. Use `error` to supply a short error label for a device that reports an error while available. Keep plugin translations in `locales/en.json`, `locales/de.json`, and other locale files inside the package. Each file is a flat JSON object mapping keys to text. Every translated key needs an English fallback. The same files supply generated controls and Vue or plain JavaScript panels for hardware, data sources, and hardware interfaces. The loader resolves display keys throughout device descriptions, setup help, nested option schemas, choices, action parameters and results, events, outputs, status, controls, and pin UI. It preserves identifiers, choice values, defaults, resource declarations, and runtime payloads. PinPilot selects the current UI language, then its base language, then English. Literal text and available PinPilot translation keys remain supported.

For example, keep `"message": "accelerationAxes"` in `plugin.json` and put this in `locales/en.json` (with the same key in `locales/de.json`):

```json
{
  "accelerationAxes": "X {0} · Y {1} · Z {2}"
}
```

A `count` message can use `{count}` and pipe-separated plural forms, such as `"linesLogged": "{count} line logged | {count} lines logged"`. Plugin translations stay scoped to their package and do not require changes to the frontend catalogs. Additional languages require only another locale file; a partial locale falls back to English per key. Flat keys may contain dots, such as `filters.equals`. You can translate a generated action-completion event with a key matching its identifier, such as `completed_read`; otherwise its label uses the English action label.

Set `pin_ui.labels` in the same order as `pin_roles` to name signals in the pin picker. Use `pin_ui.hint` for wiring instructions and `pin_ui.warnings` to map selected BCM numbers to warnings, such as `{"2": "This signal requires an external pull-down."}`.

Declare `controls` in the order they should appear on the device card. Every entry names a declared `action`.

| `type` | Behavior |
| --- | --- |
| `action` (default) | Runs an action with a button and generates a form when it takes parameters. |
| `toggle` | Reads `output` and sends the opposite state to a boolean `parameter`. For separate commands, use `action` to turn on and `off_action` to turn off. An array output is active when any entry is truthy. |
| `hold` | Sends true to a boolean `parameter` on press and false on release. |
| `range` | Sets a numeric `parameter` using its declared `min`, `max`, and `step`, and reads the current value from `output`. |
| `color` | Sends a hex color to a text `parameter`. Its `output` can publish a hex string or three 0–1 color channels. |

Use `mock_only: true` to show a control in mock mode. The action still enforces its own runtime restrictions. Labels default to the action label. Set `label` to override it and `off_label` to label the action shown when a toggle is active. Pin hints, pin labels, warnings, and control labels can reference keys from the package locale files. Control labels can interpolate `{0}` for the device name.

## Python hooks

- `resolve(kind, options)` optionally returns overrides for `outputs`, `actions`, `events`, or `resources`. PinPilot calls it during setup and restoration. Keep it independent of active device I/O.
- `open_device(kind, options, context)` opens the runtime. `Context` is available from `backend.plugins.sdk` and supplies `instance_id`, `pins`, `resources`, `mock`, `publish(values)`, and `emit(name, payload)`.
- `run(name, parameters)` handles an action. Return a mapping for a declared result. PinPilot emits `completed_<action>` after a successful explicit action call with a declared result, even if two results are identical. A result field marked `workflow_only` stays available in the action output and is omitted from the completion event.
- An action with `"dynamic_result": true` accepts extra keys in its result object alongside the declared `result` fields. With `"publish_result": true`, a live run also publishes those keys as ports.
- Use `context.publish(values)` to update live state. PinPilot emits `value_changed` when the snapshot changes after the initial publication. Declare `sample_interval_ms` (100 to 3,600,000) on a measurement action that publishes fresh readings and accepts no required inputs. PinPilot samples hardware in the background at this interval or slower. A published threshold workflow can also request sampling from a data source. Set `always_sample: true` on the measurement action when the device needs continuous background polling to detect events or publish fresh state. Such actions keep their declared sampling cadence when threshold workflows request a slower interval. Declare numeric outputs to make them available to the generic Sensor threshold trigger, where workflows configure their own threshold, reset value and duration. Background reads can emit plugin events and update live state. Action-completion events are generated by explicit action calls. The host supplies **Read current state** to devices without a user action.
- To provide a device-specific **Read current state** result, declare `__read_state` with `inspection_only: true` and a result schema, and handle it in `run(operation, inputs)`. PinPilot calls the plugin instead of returning the cached reading.
- Hardware interfaces automatically expose the last supported endpoint transactions in Live mode. Declare `hardware_interface.pin_state: true` and implement `read_pin_states()` for richer read-only snapshots, using the [hardware interface pin-state contract](HARDWARE_INTERFACES.md#live-pin-monitoring).
- Each device kind can declare one measurement action. Publish multiple outputs from that action when they share a cadence. Use separate Schedule workflows to run other actions at their own intervals.
- `context.publish_reading(values)` sends new readings for opted-in published outputs to Output history after the device opens. Send only the outputs that produced a reading, even if the value matches the previous reading. Omitted outputs produce no samples. Use `publish()` for live state and `emit()` for workflow events. Calls made within a draft action are discarded. Independent background publications are recorded while recording is enabled.
- `close()` optionally releases drivers, handles, and plugin-owned background work. `preview(kind, options)` optionally reads a sample using draft configuration. It runs separately from device instances and receives no publish or emit context.

Use JSON-compatible values on the wire. Each protocol message is limited to 2 MB. A worker call has a 15-second response limit. On interruption, PinPilot reports the failure and reopens instances using their saved configuration. Actions interrupted in flight are never replayed automatically. Resolve, preview and different device instances can run concurrently within a package.

Python packages can annotate the return of `resolve()` with `ResolveOverrides` from `backend.plugins.sdk`. Its `resources` field is a list of `ResourceClaim` dictionaries, with required keys determined by the claim's `type`. These annotations let a type checker catch missing fields before a package runs.

Hardware claims use `{"type":"gpio","pin":17}` for an exclusive BCM line, `{"type":"i2c","bus":1,"address":32}` for a shared bus with a unique address, `{"type":"spi","bus":0,"chip_select":1}` for a shared bus with a unique chip select, or `{"type":"os","path":"/dev/ttyUSB0"}` for an exclusive OS resource. A bus claim can supply `lines` for an alternate route and `exclusive` for dedicated pins. An OS claim can supply `pins`. Claim GPIO supplied through the device's pin picker through `pin_roles` only.

## Panel messages

Serve panel files from `web/`. PinPilot mounts them in a sandboxed iframe with an opaque origin. Use `parent.postMessage({protocol: 2, type, ...message}, '*')` and accept replies only from `parent`. PinPilot verifies the sending frame and scopes requests to its current device.

Load package styles and classic scripts using relative URLs within `web/`. For a live panel action, PinPilot calls `run(action, parameters)` on the Python device instance and sends its result back to the panel with the request ID.

A data source can declare `"panels": {"source": "index.html"}` to place its packaged panel in the main area of its Data Sources detail page. That replaces the generated manual action form on that page. Data sources support `setup` and `source` panels; hardware supports `setup` and `live` panels. It uses the same action and state messages as a live panel.

| Direction | Message |
| --- | --- |
| Host → panel | `init` with `kind`, public `options`, current `theme`, current `locale`, and package `translations` |
| Host → panel | `theme` with a fresh `theme` snapshot when the host appearance changes |
| Host → panel | `locale` with the active language code after a language change |
| Setup panel → host | `draft` with replacement `options`, or `invalidDraft` to disable save |
| Setup panel → host | `preview` with optional request `id` |
| Host → setup panel | `previewResult` with `id` and `result`, containing `definition` and `preview` |
| Host → live panel | `state` with live `ports`, availability, and an error when present |
| Host → live panel | `event` with the device's event name in `event` and its `payload` |
| Live panel → host | `action` with optional `id`, action name in `action`, and `parameters` |
| Host → live panel | `actionResult` with `id` and `result` |
| Source panel → host | `editJson` with `id`, a JSON text `value`, and an optional `title`. Opens the shared JSON editor. |
| Host → source panel | `editJsonResult` with `id` and `accepted`. On save, includes the parsed JSON `value`. |
| Host → panel | `error` with `id` and `message` |

Wait for the current action or editor result before issuing the next request.

Setup and live panels receive the same theme data.

- `name` is the active theme ID. `accent` is the accent preset ID, with `theme` meaning the theme's default accent.
- `colorScheme` is `light` or `dark`.
- `appearance` contains the host's `size`, `density`, `motion`, and `contrast` preferences. A `motion` value of `system` follows the panel's own `prefers-reduced-motion` media query.
- `colors` contains ready-to-use CSS colors for `canvas`, `panel`, `dialog`, `control`, `input`, `text`, `mutedText`, `brand`, `accent`, and `accentText`. Use `accentText` for text on accent-filled controls.
- `font` contains the preset ID in `value` and a CSS font stack in `family`. If PinPilot bundles the selected font, `face` contains its `name`, WOFF2 data URL in `source`, and CSS `weight` range. The default stack has a null `face`.

Register a message listener while the panel loads. The same handler can apply the initial snapshot and later updates, for example by making the colors available to the panel's own CSS.

```js
const installedFonts = new Set()

window.addEventListener('message', ({ source, data }) => {
  if (source !== window.parent || data?.protocol !== 2) return
  if (data.type !== 'init' && data.type !== 'theme') return
  if (!data.theme) return

  const root = document.documentElement
  root.style.colorScheme = data.theme.colorScheme
  root.style.setProperty('--panel-background', data.theme.colors.dialog)
  root.style.setProperty('--panel-text', data.theme.colors.text)
  root.style.setProperty('--panel-accent', data.theme.colors.accent)

  const font = data.theme.font
  if (font) root.style.fontFamily = font.family
  if (font?.face && !installedFonts.has(font.face.name)) {
    const { name, source, weight } = font.face
    const bytes = Uint8Array.from(atob(source.split(',')[1]), char => char.charCodeAt(0))
    document.fonts.add(new FontFace(name, bytes, { weight, display: 'swap' }))
    installedFonts.add(name)
  }
})
```

Load bundled font bytes through `FontFace` so they work inside the sandbox. Style text and controls with the inherited font or set their `font-family` explicitly. Give the panel default styles for the time before initialization and for older PinPilot versions.

The host form saves configuration. A preview performs the plugin's sample operation, which can include a real HTTP request, without installing the draft or triggering its connections.

## Panel translations

The host includes the package locale dictionaries as `translations` in `init`. The SDK's `usePluginI18n()` consumes that message and later `locale` messages. Vue panels can use the reactive locale and translator directly:

```js
const { usePluginI18n } = window.PinPilotUI
const { locale, t } = usePluginI18n()
// In a Vue template: {{ t('greeting', ['Pi']) }}
// Named values: t('greetingNamed', { name: 'Pi' })
// Plural forms: t('linesLogged', 3)
```

Use the same helper in plain JavaScript, redraw on `init` and `locale`, and call its returned `stop()` function when disposing the panel. Vue components clean it up automatically. Keep the full locale (for example `de-DE`) for date and number formatting; text lookup falls back through the base language and English. The app and VS Code preview both send locale files to panels, so panels need no translation imports, build-time locale list, or network requests. Vue I18n message syntax applies to interpolation and plural forms.

## Vue panels and shared controls

New VS Code projects leave `panels.setup` unset so PinPilot builds the Setup form from the device's `options` in `plugin.json`, including defaults, choices, conditional fields, and validation. This is the same pattern used by Email Client and SQLite Database. The Vue and HTML starters provide a `source` workspace with session read history for data sources, or a compact `live` panel for hardware. The extension previews Setup and Source for data sources, and Setup and Live for hardware. Actions and outputs stay declared in the manifest. Choose **App generated** to use native forms without custom panel assets.

In VS Code, choose **Vue** or **HTML / CSS / JS** for **UI authoring** before selecting **New plugin**. The wizard creates the matching files under `web/` and registers the panel in `plugin.json`. Edit the files in VS Code and inspect the result in **Live preview**. Use **Export ZIP** or **Build and install** to compile and bundle the declared panels. Official bundled updates use **Export ZIP** and the [Marketplace release workflow](https://github.com/esparham/PinPilot-Plugins#updates-for-bundled-plugins).

PinPilot provides version 1 of the browser UI SDK at `/plugin-ui/v1/sdk.js` and `/plugin-ui/v1/sdk.css`. Load both inside the panel and load your own script after the SDK. [The message example](examples/plugin-v2/web/setup.js) uses Vue render functions to compose shared controls in an accordion, open a preview drawer, and send setup changes back to PinPilot. Install the example, add **Message** in **Data Sources**, and use **Read message** on the saved source to see how its settings affect the result.

```html
<link rel="stylesheet" href="/plugin-ui/v1/sdk.css">
<script defer src="/plugin-ui/v1/sdk.js"></script>
<script defer src="panel.js"></script>
```

The script exposes `window.PinPilotUI`.

| Export | Usage |
| --- | --- |
| `Vue` | Vue 3 runtime, including `createApp`, `ref`, `reactive`, and `h`. |
| `AppSelect` | Keyboard-accessible Vue dropdown. Pass `label` and `options` as `{ value, label, disabled? }[]` with string values. Selection is kept locally; bind `v-model` when the parent needs it. Optional props include `placeholder`, `disabled`, and `required`. For search, pass `v-model:search`, filtered `search-options`, and a localized `empty-search-label`. |
| `AppRadioGroup` | Native radio group with `v-model`, `label`, and the same option shape. Supports `disabled` and `required`. |
| `AppText` | Slot for text. Set `as` to choose a semantic element such as `p`, `span`, or `h2`. Set `variant` to `body`, `heading`, `muted`, or `label`. |
| `AppButton` | Native button with a content slot, standard DOM attributes and events, and `neutral`, `accent`, `danger`, and `ghost` variants (`primary` aliases `accent`). Its default `type` is `button`. |
| `AppAccordion` | Animated expandable section. Pass a `label` or a custom `#summary` slot. Use the default slot for the content and optionally bind `v-model:open`. |
| `AppDrawer` | Modal panel at the end of the viewport. Pass an accessible `label` and bind `v-model:open`. The default slot receives `close`. It supports Escape, focus trapping and restoration, and optional `dismiss-on-backdrop`. Override `--app-drawer-width` on the component to change its width. |
| `onPanelMessage(handler)` | Receives protocol 2 messages from the parent and applies theme and language updates to the panel document. Register during startup. The return value removes the listener. Omit the handler when you only need appearance updates. |
| `sendPanelMessage(type, payload)` | Sends a protocol 2 message to PinPilot. Use ordinary JSON-compatible data, including an explicit request ID when awaiting a reply. |
| `useSourcePanel(titleKey)` | Vue source workspace helper with reactive options, ports, locale, availability, error and busy state. Call `run(action, parameters)` to await a correlated action result. The helper manages the listeners and pending requests during the component lifecycle. |

Use the exported Vue components with your own layouts, reactive state, components, and CSS. Standard attributes such as `class`, `style`, `aria-describedby`, and `disabled` can be passed to the components where their underlying element supports them. The components and styles run inside the panel, and the panel communicates with PinPilot through the protocol above.

### Component catalog

The additional controls are available on `window.PinPilotUI` from the same v1 SDK URL. Use ordinary Vue slots for content and DOM attributes for labels, IDs, constraints, and events. With render functions, bind `v-model` as `modelValue` and `'onUpdate:modelValue'`, or `open` and `'onUpdate:open'` for dialogs and drawers.

| Components | Usage |
| --- | --- |
| `AppBox`, `AppStack`, `AppFlex`, `AppGrid`, `AppShell` | Compose panel layouts. A shell exposes `header`, `sidebar`, and `footer` slots around the default content. Set `--app-gap` for spacing and `--app-columns` for grid columns. |
| `AppDivider`, `AppSpacer`, `AppAspectRatio`, `AppScrollArea` | Add a separator, flexible space, a ratio box, or a keyboard-focusable scrolling region. Optional CSS properties are `--app-gap`, `--app-ratio`, and `--app-scroll-height`. |
| `AppBadge`, `AppAvatar`, `AppIcon` | Badges accept `label` and optional `tone`. Avatars accept `src`, an accessible `label`, and fallback `initials`. Icons accept `name` (`home`, `settings`, `close`, `check`, or `info`), `size`, and optional accessible `label`; use the icon slot for custom artwork. |
| `AppMedia`, `AppCard`, `AppStat`, `AppEmptyState` | Media accepts `src`, `kind` (`image`, `video`, or `audio`), `alt` for images, `label` for players, and `caption`. Add video captions through the `tracks` slot. Playback is same-origin and the panel blocks nested frames. Cards take `title` and `description`, with optional `header` and `footer` slots. Stats take `label`, `value`, and `detail`. Empty states take `title` and `description`, with optional `icon` and `actions` slots. |
| `AppIconButton`, `AppToggle`, `AppLink` | Pass `label` and `icon` (or an icon slot) to an icon-only button, and `href` or `to` to a link. Links use Nuxt navigation in the host app and browser navigation in plugin documents. Bind a boolean with `v-model` on a toggle. Set `as-switch` for switch semantics. |
| `AppInput`, `AppTextarea`, `AppCheckbox`, `AppCheckboxGroup` | Bind `v-model` on inputs; Input and Textarea accept a visible `label` and optional `id`. `AppInput` supports native types such as `text`, `number`, `range`, `date`, and `time`. Range and date/time values are strings. Bind a checkbox group to a string array and provide `label` and `options` as `{ value, label, disabled? }[]`. A standalone checkbox can bind to a boolean or join an array through its `value` attribute. |
| `AppRangeSlider` | Bind `[lower, upper]` with `v-model`. Pass `lower-label` and `upper-label` and optionally `min`, `max`, `step`, or `disabled`. Each endpoint has a keyboard-accessible slider. |
| `AppFileInput`, `AppDropzone`, `AppForm` | Pass native file attributes such as `accept` and `multiple`. The `files` event provides a local `File[]`. The dropzone accepts either file selection or drag and drop and emits `rejected` for files excluded by its drop constraints. Forms accept `submit-label` and `busy`, and expose an `actions` slot. Handle `@submit.prevent` to keep native validation and handle submission in the panel. Send JSON-compatible values through the message bridge. |
| `AppTabs`, `AppBreadcrumb`, `AppPagination`, `AppStepper`, `AppNavbar`, `AppSidebar` | Tabs take `label`, `tabs` as `{ value, label }[]`, and a named slot per tab value (or a default slot receiving `{ tab }`). The first enabled tab is selected locally; optionally bind `v-model`. Tabs can be disabled. Pagination starts at page 1 and clamps out-of-range values. Optionally bind the page with `v-model`; pass `pages`, and localized `label`, `previous-label`, and `next-label`. A stepper takes `steps` as `{ value, label, disabled? }[]` and the current value via `v-model`. Set `interactive` for step buttons. Breadcrumbs take `label` and `items` as `{ label, href? }[]`, with the last item marked as the current page. Navbars and sidebars accept `label` and `items` as `{ href, label, current? }[]`. Sidebars also accept `title`. |
| `AppDialog`, `AppPopover`, `AppTooltip` | Dialogs take `label` and `v-model:open`, offer a scoped `close` callback, and accept `alert` for alert-dialog semantics. Give initial focus to a control with `autofocus` where appropriate. Pass `trigger-label` to render a popover with its own trigger, or pair the popover's `id` with an external button's `popovertarget`. Pass tooltip `text` and bind the default slot’s `describedBy` value to `aria-describedby` on a focusable trigger. |
| `AppMenu` | Supply `label` and `items` as `{ value, label, disabled? }[]`. Listen for `select`. Set `context` to also open the menu by right-click or Shift+F10 on its trigger. |
| `AppAlert`, `AppToast`, `AppProgress`, `AppSpinner`, `AppSkeleton` | Alerts take `title`, `message`, and optional `urgent` or `dismiss-label`. Alerts dismiss themselves and emit `dismiss`; bind `v-model:open` to control visibility. Alerts and toasts default to polite status announcements. Bind toast visibility with `v-model:open` and supply a localized `dismiss-label` or use the slot’s `close` callback. Toasts also accept `label`, `message`, and optional `duration` in milliseconds. Progress takes native `value` and `max`, an accessible `label`, and an `accent`, `primary`, `neutral`, `warning`, or `danger` tone. Spinner is a legacy alias for Loader; use Loader for new panels. Use `lines` for an animated multi-line skeleton; reduced motion is respected. |
| `AppTable` | Pass `columns` as `{ key, label }[]` and `rows` as `{ id, cells }[]`, keyed by column in `cells`. Flat rows and `{ field, label }` columns are also supported. The table renders headers, rows, and cells. Use `caption` and `empty-text` for discoverability and empty states. Override individual headers or cells with `header-<key>` and `cell-<key>`. The `footer` slot takes table rows. |
| `AppDataGrid` | Uses the same column and row data as the table. Pass `label` and set `sortable: true` on columns to enable sorting. Use a named slot per column key for custom rendering, or `empty-text` or the `empty` slot for an empty-state message. |
| `AppList`, `AppTimeline` | Lists accept `items` as `{ id, title, description?, href? }[]` and optional `ordered`. Timelines take `{ id, title, time?, dateTime?, description? }[]`, where `time` is display text and `dateTime` is its machine-readable value. Both support an `item` slot, `empty-text`, and an `empty` slot. |
| `AppCodeEditor` | Bind code as a string with `v-model`. Pass `label` and use `language="javascript"` or `language="python"` for language support. The built-in format button loads Babel/Ruff only on request, preserves invalid source, and reports errors. `format-label` overrides the button text. Formatting stays in the browser; the plugin policy allows WebAssembly compilation without granting JavaScript eval, same-origin access, or network connections. |

For example, this Vue panel can render a table with formatted readings and a data-driven list without writing table markup or list items:

```js
const { Vue: { h }, AppTable, AppList } = window.PinPilotUI

function renderReadings(readings) {
  return [
    h(AppTable, {
      caption: 'Sensor readings',
      columns: [{ key: 'name', label: 'Sensor' }, { key: 'temperature', label: 'Temperature' }],
      rows: readings.map(({ id, name, temperature }) => ({ id, cells: { name, temperature } })),
      emptyText: 'No readings yet',
    }, { 'cell-temperature': ({ value }) => `${value} °C` }),
    h(AppList, {
      items: readings.map(({ id, name }) => ({ id, title: name })),
      emptyText: 'No sensors available',
    }),
  ]
}
```

Plain HTML panels can also use `field-label`, `field-control`, `device-action`, and `device-action-on`. For panel-specific CSS, use the theme variables `--pp-canvas`, `--pp-panel`, `--pp-dialog`, `--pp-control`, `--pp-input`, `--pp-text`, `--pp-mutedText`, `--pp-brand`, `--pp-accent`, `--pp-accentText`, `--pp-font`, and `--pp-line`. The SDK stylesheet provides defaults before the first host message.

### Compile a Vue single-file component

For a panel declared as `"setup": "settings.html"`, put the source in your plugin’s `web/` directory. Add `settings.panel.ts` alongside `settings.html`; the build discovers it from `plugin.json`. Use the same naming rule for each setup, live, or source panel.

```ts
// web/settings.panel.ts
import { createApp } from 'vue'
import Panel from './Panel.vue'

const { AppButton, AppSelect, onPanelMessage } = window.PinPilotUI
onPanelMessage()
createApp(Panel)
  .component('AppButton', AppButton)
  .component('AppSelect', AppSelect)
  .mount('#app')
```

From a PinPilot checkout with the frontend dependencies installed, run:

```sh
npm --prefix frontend run build:plugin-panel -- /path/to/your/plugin
```

For a standalone package, the command writes `settings.panel.js` and `settings.panel.css` beside the entry (the stylesheet may be empty). For a repository plugin under `backend/plugins/`, it writes them to `frontend/public/plugin-ui/v1/panels/<plugin-id>/`; use those absolute public URLs in the HTML, as the VS Code generator does. In `settings.html`, add `<main id="app"></main>`, load `/plugin-ui/v1/sdk.js` before `settings.panel.js`, and load `/plugin-ui/v1/sdk.css` before the optional panel stylesheet. Use relative URLs for the generated panel files. Include the HTML and generated files when you ZIP the plugin. PinPilot serves the SDK and runs the compiled panel inside the existing sandbox.

The regular frontend build discovers bundled panel entries using the same convention and serves their bundles under `/plugin-ui/v1/panels/<plugin-id>/`. The development server watches their source files and reloads the dashboard after a rebuild. New manifests and `.panel.ts` entries are discovered while the dev server is running; no restart is needed. When the single-plugin command targets a repository plugin under `backend/plugins/`, it writes to the same public asset directory. For standalone packages, it writes bundles alongside the HTML under `web/`.

## Reference flows

- **HTTP → LED**. In **Data Sources**, configure **HTTP request** and map a response field to an output called enabled. In **Automations**, choose **Send request completed** as the trigger. Add **Set LED** and bind enabled from the trigger output.
- **Button → file → LED**. Add **Button (v2)** and **LED (v2)** on distinct GPIO lines. Add a **File reader** with a readable JSON file with an enabled field. Start the workflow with **Pressed**, add **Read file**, then add **Set LED**. Bind its enabled input to the file reader’s result. In mock mode, the button’s simulation action can send presses and releases.
- The **If** step routes a workflow by comparing values. After changing a device’s configuration, test the steps that use its fields before publishing the workflow.

Software verification uses mock GPIO, a loopback HTTP fixture, and temporary files. Physical Raspberry Pi GPIO, I²C, and SPI are pending verification on a board with the corresponding peripherals.


## Pass event data into an HTTP request

PinPilot migrates existing instances of the retired HTTP reference plugin to **HTTP request** during startup. Their saved HTTP settings, JSON Pointer mappings, `status` output, and automation references carry over.

Set up an **HTTP request** source with its default URL and method. Use a **Schedule** trigger to send requests on a recurring basis. In **Automations**, choose **File logger → Value changed** and **HTTP request → Send request**.

In the **Send request** step’s settings, choose **From a step** for **Body** and select **Last line** to send plain text. For JSON, choose **Build object**, add a field such as message, and bind its value to **Last line**. Build headers and query parameters the same way, or bind an entire object. **Request URL** accepts a fixed URL or an output containing a URL. Bind **Bearer token** to a raw token from an earlier step, or use **Headers** to bind a complete Authorization header or an API key header. An HTTP source created in Automations can get its entire URL from the step binding. Sources created in Automations stay off the Data Sources page. The step output includes HTTP status, mapped fields, and a bounded response body for later steps.

In the next step, open an input and choose **From a step → Send request → result** to select a mapped field. Saved mappings are available during setup. Run the HTTP step once to discover fields returned by a custom JavaScript transform.

Literal or bound step inputs apply to that invocation. A body override replaces the saved body. Named headers and query parameters add or replace matching saved entries. Saved headers, query options, body, and HTTP authentication apply to their configured origin. Supply any values for a different origin explicitly in the action.

To inspect the response as its own step, click **+** after **Send request** in Automations and choose **Show result**. PinPilot selects the full result from the previous step. To inspect just the response body, bind **Output to show** to **Send request → result → response_body**. Draft tests show the value in the step. Live runs record it in the run history.


## Build a workflow

Open **Automations → New workflow**. The canvas shows the workflow while the panel guides you through the selected step. Choose a device and event, then capture an event, enter sample JSON, or continue without a sample. Pick the next device and action. On **Set up the step**, expand an input to configure it. **Input data** shows the latest available output from earlier steps as you edit the workflow. Select or drag a field to bind it. Use **Build object** to combine values in nested inputs such as HTTP JSON bodies.

Choose **Manual** as the trigger to run the workflow on demand. After publishing, select **Run now** in the list or editor to execute the published revision and record it in run history.

In an **If** step, choose **Compare values** for a comparison or **JavaScript** for a custom condition. Bind an earlier output as **Data for JavaScript**, or use **Build object** to pass several named values. Define `function condition(data)` and return `true` or `false` to choose the branch. Testing the step shows which branch it takes.

- **All rules match** and **Any rule matches** let you add several comparisons to an **If** step.
- **Switch** checks cases in order and takes the first match. Use **Default** for values that match no case.
- **Transform** runs `function transform(data)` and exposes its JSON return value as `result.value`.
- **For each** runs the **For every item** branch in order for up to 100 items. Inside the loop, bind `result.item` and the zero-based `result.index`. The **After the loop** branch runs once after successful completion and can use `result.count` and `result.iterations`. A failed item ends the loop. Tests inside a loop use **Run to here** to supply the current item.

**Run step** uses the draft's available samples. **Run to here** executes the selected path up to that step. Device actions in tests can perform real operations. Pin an output to reuse it in draft runs. Publishing activates the saved revision for live events and live runs use fresh outputs. Open **More options → Run history** from the workflow outline to see recent executions and their redacted step details.

## Extend a Pico

A device that needs a new Pico operation can include a MicroPython source file under
`pico/` in its plugin ZIP. Declare the module in the top-level `pico_extensions`
array. A device requests the capability on a terminal and calls it with
`context.access()` as it would any other hardware interface operation.

```json
{
  "pico_extensions": [{
    "id": "pulse",
    "file": "pulse.py",
    "version": "1.0.0",
    "loader_api": 1,
    "boards": ["pico_interface", "pico_wired_interface"],
    "capabilities": {"example-plugin.pulse": ["GP2", "GP3"]}
  }]
}
```

Prefix new capabilities with the package's `plugin_id` and a dot. The device's
terminal capability must match that full name. List the physical GPIO endpoints
eligible for each capability. Existing pin assignments and transport reservations
still apply. `pico_interface` is the Pico W device kind and `pico_wired_interface`
is the wired Pico device kind.

The module exports `handlers(context)` and returns a mapping from each declared
capability to a callable. Each handler receives `(numbers, values)`. Both
arguments use GPIO endpoint IDs as keys. `numbers` maps them to GPIO numbers
and `values` holds the JSON request values. Return `None` or a JSON-serializable
mapping keyed by endpoint. Validate the request before touching hardware. Use
`context["prepare"](pin_number)` before taking over a GPIO to release cached
firmware drivers on that pin. Keep startup free of hardware side effects and
complete each request within the Pico's reply window.

The Hardware editor checks the selected Pico for the module and prompts for USB
installation when needed. The board restarts and reports the loaded revision.
An existing built-in ARGB capability satisfies the first-party ARGB plugin. To
test the ARGB module on an extension-capable board with USB recovery available,
set `BUILTIN_ADDRESSABLE_LED = False` in the board's `settings.py` and restart
before running setup. Extensions run as trusted MicroPython on the selected
board. Mock mode simulates installation and write acknowledgments.

### Bundle MicroPython dependencies

An extension can add a `dependencies` array alongside `file` in its manifest
entry. List every MicroPython-compatible source file it needs, including
transitive dependencies. Paths are relative to `pico/` in the same plugin ZIP.

```json
{
  "file": "pulse.py",
  "dependencies": ["timing.py", "codec/__init__.py", "codec/frame.py"]
}
```

PinPilot loads the entry file as the root of the bundle. In `pulse.py`, use
`from .timing import delay` or `from .codec.frame import encode`. Every
dependency subpackage needs its own listed `__init__.py`. MicroPython built-ins
such as `machine`, `time`, and `binascii` use normal imports and need no manifest
entries. Host requirements still go in `requirements.txt`.

PinPilot uploads the entry point and dependency files together over USB. Each
installation uses its own import namespace. Changing a dependency changes the
extension revision, and rollback restores the previous entry point with its
matching dependencies. The Pico upload uses the files from the ZIP and can run
offline. An extension can list up to 16 dependency files. Each source file can
be up to 16 KiB, with up to 64 KiB total per extension.
