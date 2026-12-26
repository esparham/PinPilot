# Components

- `ui/`: shared, theme-aware Vue components exported to plugin panels through
  `../plugin-ui/index.ts`. These must work in plain Vue without Nuxt, Tailwind,
  app composables, or the host's locale plugin.
- `application/`: PinPilot screens, workflow/device editors, and app services.
  `AppConfirmation`, `AppModal`, and `AppSwitch` are app-specific despite their names.

Nuxt auto-imports both directories without directory prefixes. Relative imports
from the SDK and tests must reference the appropriate directory.

## State and data

Accordion, Alert, Dialog, Drawer, and Toast accept `v-model:open`. Select, Tabs,
Pagination, Toggle, and the code editor accept `v-model`. Each works without a
parent model; bind one when the parent needs to read or change the value.
Dialog and Drawer start closed; Toast and Alert start visible.

Table and DataGrid accept either `{ key: 'name', label: 'Name' }` columns with
`{ id: 'one', cells: { name: 'Example' } }` rows, or `{ field: 'name', label: 'Name' }`
columns with flat `{ name: 'Example' }` rows. Mark columns `sortable: true` to
allow sorting in DataGrid. Use `#name="{ value, row }"` for a custom DataGrid cell,
or `#cell-name` on Table. The default DataGrid slot is a fallback for every cell.

Input and Textarea accept a visible `label`, `id`, native control attributes,
and `v-model`. Native events and exposed `focus()` still target the control.
Tabs default to the first enabled tab and support named slots matching each
value or a default slot receiving `{ tab }`. Tabs and the active panel share a border and spacing so controls in the panel can align with its tabs. Pagination starts at page 1 and
clamps to the available range.

Use `accent` for the main action color on Button, Badge, and Progress.
`primary` is an equivalent alias for existing callers. Neutral and danger
variants remain available; Badge and Progress also have a warning tone.

Link, Breadcrumb, Navbar, and Sidebar use NuxtLink in the host via the
`PinPilotLink` adapter. In isolated plugin documents they use browser links.
Icon supports home, settings, close, check, and info names; use its slot for
other SVGs. Give IconButton a `label` for an accessible name.

CodeEditor includes JavaScript/Python formatting, loads formatters only on
request, and reports formatting failures without replacing the source. Offline
preview hosts can set `data-pinpilot-formatter` on a script element to supply a
local or data URL for that lazy formatter. Toast
accepts `label`, `message`, optional `duration` in milliseconds and `dismissLabel`.
Tooltip accepts `text` (or `message`) and a trigger slot receiving `describedBy`;
connect that ID with `aria-describedby` on a custom trigger. A `label` provides
a built-in button trigger.

## Why the small components remain

These are public SDK names, so retaining them avoids breaking installed plugins:

| Component | Purpose |
| --- | --- |
| Alert | Persistent notice with optional actions and dismissal. Toast adds transient notification behavior. |
| Box | Unstyled container that can receive layout attributes. Prefer Card for a styled panel. |
| EmptyState | Placeholder for an empty collection, with explanation, icon, and recovery action slots. |
| ScrollArea | Bounded overflow region, including keyboard scrolling and wide-table containment. |
| Shell | Header, sidebar, content, and footer layout slots for plugin workspaces. |
| Sidebar | Styled vertical navigation with header and footer slots. |
| Stat | Metric value with label and detail. |
| Stepper | Existing SDK step indicator; prefer Tabs for switching workspace views. |
| Toggle | A pressed action with `aria-pressed`; `asSwitch` supplies switch semantics. |

Spinner's duplicate implementation was removed. Its legacy SDK export aliases
Loader; new panels should use Loader. Confirmation remains an application
component because it resolves `useAppConfirm()` promises and cancels pending
confirmations on navigation. ModalTransition stays internal to the application: it teleports a modal and
keeps its exit transition alive when a parent removes the modal or its builder
with `v-if`. Moving that transition inside the removed component loses the
closing animation. Plugin-facing Dialog and Drawer manage their own open state.
