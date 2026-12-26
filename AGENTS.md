# PinPilot agent guide

PinPilot is a self-hosted Raspberry Pi and Linux automation app. FastAPI and Socket.IO run devices and workflows in one Python service backed by SQLite. Nuxt supplies the control panel and builds static assets that FastAPI serves in production.

## Graphify workflow

- Read [the graph report](graphify-out/GRAPH_REPORT.md) for architectural orientation before scanning directories.
- If `graphify-out/graph.json` is missing, run `graphify extract . --code-only` from the repository root to build the shared frontend and backend graph locally.
- Use `graphify query`, `graphify path`, and `graphify explain` from the root before searching raw files. For frontend and backend API contracts, query both sides and match route or event names in source when the graph has no direct edge.
- Run `graphify update .` from the root after structural code changes that are still uncommitted.

## Stack and map

- `backend/` contains the Python 3.10+ service entry points (`main.py` and `cli.py`), REST API (`api/`), workflow engine (`automation/`), board and device management (`devices/`), service runtime (`runtime/`), authentication and credentials (`security/`), and SQLite persistence and project transfer (`storage/`). SQL lives in `backend/sql/` and tests in `backend/tests/`. Core dependencies are in `backend/requirements.txt`. Keep plugin-specific dependencies in each plugin's `requirements.txt`; `backend/install_requirements.py` discovers bundled plugin requirements automatically.
- `backend/plugins/` contains built-in hardware and data sources, v2 package discovery in `core/`, and drivers and worker code in `runtime/`. The backend uses FastAPI/Pydantic, Uvicorn, python-socketio, GPIO Zero, smbus2, Linux spidev and Adafruit DHT, HTTPX, QuickJS, Cryptography, and Paho MQTT.
- `frontend/` contains Nuxt 4, Vue 3, TypeScript, Tailwind CSS 4, Nuxt i18n, Socket.IO Client, and Babel helpers for the JavaScript editor. Use Node.js 22.22+ and npm. See `frontend/AGENTS.md` for UI paths and conventions.
- `deploy/` contains the source installer, Debian package builder, systemd unit, admin CLI wrapper, and Pi SSH development helper. `.github/workflows/debian-package.yml` builds and publishes release packages. Use `docs/ARCHITECTURE.md` for system contracts and `docs/` for plugin guides and examples.

## Set up and verify

Run from the repository root.

```sh
python3 -m venv .venv
.venv/bin/python backend/install_requirements.py
npm --prefix frontend ci
```

- Run `./dev-backend.sh` and `./dev-frontend.sh` in separate terminals. Open `http://localhost:3000`. The backend uses mock GPIO on loopback port 8000. Install Mosquitto, use an existing local broker, or export `PINPILOT_MQTT_HOST` for a configured broker.
- Configure the backend through shell environment variables or systemd. Copy [`.env.example`](.env.example) to the ignored `.env` for optional local overrides and load it using the [development configuration instructions](docs/DEVELOPMENT.md#local-configuration).
- For backend changes, run the backend commands in the [development test recipe](docs/DEVELOPMENT.md#run-tests-and-build), which sets mock GPIO and disposable state. For frontend changes, run `npm --prefix frontend run build` and exercise the affected UI in mock mode. Run both for changes that cross the API boundary.
- Run `git diff --check` before handing off changes. Report failed or skipped checks and any hardware behavior that still needs a Pi test. There is no configured standalone lint, type-check, or frontend test command.

## Working rules

- Preserve existing device kinds, action/event identifiers, workflow bindings, and persisted fields. Update the frontend types and localized labels when changing a shared contract.
- Keep runtime state, `.env`, keys, installed plugins, `.venv/`, `node_modules/`, `.nuxt/`, `.output/`, `dist/`, Python caches, and Debian packages out of commits. Update `frontend/package-lock.json` through npm only when the dependency change requires it. Change SQLite upgrade code only for an intentional compatibility change.
- Use mock GPIO and disposable state for routine verification. Keep secrets out of logs, fixtures, and exports. Treat v2 workers and trusted script runtimes as code running with the service account's access.
- Preserve existing worktree changes. Use short imperative commit subjects, as in the repository history. For a PR, describe behavior changes, checks run, and any deployment or hardware impact.

## Update Help before committing

Wait for the user to explicitly ask for a commit before editing [PinPilot Help](frontend/app/help/en/README.md) or updating its screenshots. Once they ask, review the app changes going into that commit for changes to screens, UI labels, setup, commands, workflows, or plugin development. Update the affected English chapters before committing.

Add a chapter for a new workspace section and update the guide index so the app includes it. Refresh any screenshot that no longer matches the documented UI or steps. Capture screenshots in the English UI with disposable mock data. Internal changes that leave the documented experience accurate need no Help edits.

Verify the updated instructions, links, and screenshots. Stage the Help updates with the app changes, run `git diff --cached --check`, and commit them together.

## GitHub branches

- Run `git fetch origin` before creating a PR branch. Start from `origin/main`, or from the intended parent branch for a stacked PR. The historical local `main` has a different root from GitHub's `main`.
- Before pushing a branch intended for `main`, run `git merge-base origin/main HEAD`, `git log --oneline origin/main..HEAD`, and `git diff --stat origin/main...HEAD`. Repeat the checks against the intended parent for a stacked PR. If a merge base is missing, replay the intended commits on a fresh branch from the remote base.
- After pushing, verify the remote branch points to the exact local commit and that GitHub shows the expected comparison before handing off a link.
