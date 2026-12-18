# Frontend agent guide

- Keep file-based routes and layouts in `app/pages/` and `app/layouts/`. Use PascalCase for shared Vue components, `use…` for composables, and `<script setup lang="ts">` for interactive components. Match local formatting with two-space indentation, single-quoted TypeScript strings, and semicolon-free statements.
- Use `app/composables/usePinpilot.ts` for shared session, device, and live Socket.IO state. Keep serializable data in Nuxt `useState` and keep sockets and functions outside it. Use same-origin `/api` requests and preserve the existing Socket.IO polling fallback in Nuxt dev.
- Keep workflow models and bindings in `app/utils/workflow.ts` aligned with `backend/automation/models.py` and `backend/automation/values.py`. Reuse the schema-driven field and plugin controls in `app/components/` when editing device or source forms.
- Render API failures using the existing `detail` handling and translated fallbacks. Add or update labels in both `i18n/locales/en.json` and `i18n/locales/de.json`. Reuse Tailwind utilities and the theme tokens in `app/assets/css/`.
- At the [pre-commit Help review](../AGENTS.md#update-help-before-committing), check the affected English chapters against the final UI labels, navigation, and steps. Refresh screenshots in `public/help-images/` when relevant and keep existing chapter URLs and heading anchors stable where possible.
- Keep the Nuxt production build compatible with static delivery from FastAPI. Use `npm --prefix frontend run build` from the root, then exercise the changed screens against `./dev-backend.sh` and `./dev-frontend.sh`. Check the affected copy in English and German.

## Graphify workflow

- Read [the shared graph report](../graphify-out/GRAPH_REPORT.md) before scanning directories. Use `../graphify-out/` for the unified graph and run all Graphify commands from the repository root.
- If `../graphify-out/graph.json` is missing, run `graphify extract . --code-only` from the root.
- Use `graphify query`, `graphify path`, and `graphify explain` before searching raw files. For API contracts, query both stacks and match route or event names in source when the graph has no direct edge.
- Run `graphify update .` after structural code changes that are still uncommitted.
