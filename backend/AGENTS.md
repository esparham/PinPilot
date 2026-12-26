# Backend agent guide

- Use `main.py` for ASGI assembly, `api/` for REST routes and payloads, and `runtime/service.py` for lifespan, Socket.IO dispatch, and device orchestration. Keep workflow persistence and routes in `automation/workflows.py`, models, bindings, validation, and execution in `automation/`, schedule and threshold logic in `automation/timed_triggers.py`, and SQLite initialization and upgrades in `storage/db.py`. Keep authentication and credentials in `security/` and board and device management in `devices/`. Store named SQL statements in `sql/*.sql` and load them with `backend.sql.statement()`.
- Use four-space indentation, `snake_case` for functions and variables, `PascalCase` for classes, and type annotations where they clarify an interface. Use Pydantic for request and workflow models. Translate validation and runtime errors to the existing `HTTPException` responses at the API boundary.
- Use `backend.storage.db.connect()` and parameterized SQL. Preserve stored JSON compatibility and the separation between drafts, published revisions, and run records. Keep schema upgrades repeatable and verify upgrades using an existing database fixture or throwaway copy.
- Route GPIO ownership and bus/resource validation through `HardwareManager` and `devices/board.py`. Pass ordered BCM pins to drivers. Release handles and claims on failure and teardown. Keep blocking driver or worker calls off the async event loop and preserve per-device action serialization.
- Group plugin validation and package handling under `plugins/core/` and device drivers and workers under `plugins/runtime/`. Keep `plugins/base.py`, `plugins/sdk.py`, and `plugins/v2.py` as the public import surface.
- Keep `kind`, action/event names, and output ports stable. Use the existing `DeviceDefinition` helpers for built-in declarations and `plugins/sdk.py` for v2 hooks and resource claims. Mirror contract changes in the UI and consult the [plugin protocol](../docs/plugin-protocol-v2.md).
- At the [pre-commit Help review](../AGENTS.md#update-help-before-committing), check the English guide for changes to installation, administration, device or workflow behavior, and plugin authoring. Update the plugin protocol reference when the documented contract changes.
- Preserve `require_user`, Socket.IO cookie authentication, webhook token checks, public option filtering, and credential redaction. Use the existing credential resolver and scrubbers when introducing a new consumer or log path.
- Place backend tests in `tests/` and plugin tests in `tests/plugins/` using the existing `unittest` patterns, disposable SQLite files, and mock GPIO. Run the full [backend suite](../docs/DEVELOPMENT.md#run-tests-and-build) from the root. Run the standalone response-mapping checks explicitly. Use `bash deploy/pi-dev.sh test pi.local` for the mock suite on a Pi you control.

## Graphify workflow

- Read [the shared graph report](../graphify-out/GRAPH_REPORT.md) before scanning directories. Use `../graphify-out/` for the unified graph and run all Graphify commands from the repository root.
- If `../graphify-out/graph.json` is missing, run `graphify extract . --code-only` from the root.
- Use `graphify query`, `graphify path`, and `graphify explain` before searching raw files. For API contracts, query both stacks and match route or event names in source when the graph has no direct edge.
- Run `graphify update .` after structural code changes that are still uncommitted.
