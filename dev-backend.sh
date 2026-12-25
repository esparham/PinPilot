#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"
repo_dir="$(pwd -P)"
python="$repo_dir/.venv/bin/python"
if [[ ! -x "$python" ]] || ! "$python" --version >/dev/null 2>&1; then
  echo "Cannot run .venv/bin/python. Move any existing .venv aside, recreate it with this host's Python, and run backend/install_requirements.py. See README.md." >&2
  exit 1
fi
export PATH="$repo_dir/.venv/bin:$PATH"

export PINPILOT_GPIO_MODE="${PINPILOT_GPIO_MODE:-mock}"
export PINPILOT_ENABLE_NODE_SCRIPTS="${PINPILOT_ENABLE_NODE_SCRIPTS:-1}"
export PINPILOT_ENABLE_PYTHON_SCRIPTS="${PINPILOT_ENABLE_PYTHON_SCRIPTS:-1}"
mkdir -p backend/data
backend=("$python" -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
  --reload-dir "$repo_dir/backend" --reload-exclude "$repo_dir/backend/data"
  --reload-include "*.json" --reload-include "*.mjs" --reload-include "*.sql")

if [[ -n "${PINPILOT_MQTT_HOST:-}" ]]; then
  exec "${backend[@]}"
fi

export PINPILOT_MQTT_HOST=127.0.0.1
export PINPILOT_MQTT_PORT="${PINPILOT_MQTT_PORT:-1883}"
if [[ ! "$PINPILOT_MQTT_PORT" =~ ^[0-9]{1,5}$ ]] || (( 10#$PINPILOT_MQTT_PORT < 1 || 10#$PINPILOT_MQTT_PORT > 65535 )); then
  echo "PINPILOT_MQTT_PORT must be between 1 and 65535." >&2
  exit 2
fi
if "$python" -c 'import socket, sys; sys.exit(socket.socket().connect_ex(("127.0.0.1", int(sys.argv[1]))) != 0)' "$PINPILOT_MQTT_PORT"; then
  exec "${backend[@]}"
fi
if ! command -v mosquitto >/dev/null; then
  echo "Install Mosquitto for local MQTT, or set PINPILOT_MQTT_HOST to your broker." >&2
  exit 1
fi

broker_config=$(mktemp)
broker_pid=''
backend_pid=''
cleanup() {
  if [[ -n "$backend_pid" ]]; then
    kill "$backend_pid" 2>/dev/null || true
    wait "$backend_pid" 2>/dev/null || true
  fi
  if [[ -n "$broker_pid" ]]; then
    kill "$broker_pid" 2>/dev/null || true
    wait "$broker_pid" 2>/dev/null || true
  fi
  rm -f -- "$broker_config"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

cat > "$broker_config" <<EOF
listener $PINPILOT_MQTT_PORT 127.0.0.1
allow_anonymous true
EOF
mosquitto -c "$broker_config" &
broker_pid=$!

"${backend[@]}" &
backend_pid=$!
wait "$backend_pid"
