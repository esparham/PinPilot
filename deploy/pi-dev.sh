#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 || $# -gt 2 ]]; then
  echo "Usage: $0 {sync|test|serve} [ssh-host]" >&2
  exit 2
fi

mode="$1"
target="${2:-pi.local}"
case "$mode" in
  sync|test|serve) ;;
  *) echo "Choose sync, test, or serve." >&2; exit 2 ;;
esac
if [[ ! "$target" =~ ^([a-zA-Z0-9_][a-zA-Z0-9_.-]*@)?[a-zA-Z0-9_][a-zA-Z0-9_.-]*$ ]]; then
  echo "Use an SSH host alias or user@hostname." >&2
  exit 2
fi

source_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ssh "$target" 'mkdir -p "$HOME/pinpilot-dev/backend"'
rsync -az --delete --delay-updates \
  --exclude='/data/' --exclude='__pycache__/' --exclude='*.py[cod]' \
  --exclude='.env' --exclude='.env.*' --exclude='.DS_Store' \
  -- "$source_dir/backend/" "$target:pinpilot-dev/backend/"

if [[ "$mode" == sync ]]; then
  exit 0
fi

prepare_backend='
set -eu
cd "$HOME/pinpilot-dev"
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
fi
requirements_hash=$(.venv/bin/python backend/install_requirements.py --fingerprint)
if [ "$requirements_hash" != "$(cat .venv/pinpilot-requirements.sha256 2>/dev/null || true)" ]; then
  .venv/bin/python backend/install_requirements.py
  printf "%s\n" "$requirements_hash" > .venv/pinpilot-requirements.sha256
fi
'

if [[ "$mode" == test ]]; then
  ssh "$target" "$prepare_backend"'
export PINPILOT_GPIO_MODE=mock
test_state=$(mktemp -d)
trap '\''rm -rf -- "$test_state"'\'' EXIT
export PINPILOT_DB_PATH="$test_state/pinpilot.db"
export PINPILOT_SECRET_FILE="$test_state/secret.key"
export PINPILOT_PLUGIN_DIR="$test_state/plugins"
.venv/bin/python -m unittest discover
.venv/bin/python -m backend.tests.plugins.test_response_map
'
else
  ssh -t -o ExitOnForwardFailure=yes -L 127.0.0.1:8001:127.0.0.1:8001 "$target" "$prepare_backend"'
if ! .venv/bin/python -m pip show lgpio >/dev/null 2>&1; then
  PYPI=1 .venv/bin/python -m pip install "lgpio>=0.2.2.0,<0.3"
fi
mkdir -m 0700 -p state
export PINPILOT_DB_PATH="$PWD/state/pinpilot.db"
export PINPILOT_SECRET_FILE="$PWD/state/secret.key"
export PINPILOT_GPIO_MODE=real GPIOZERO_PIN_FACTORY=lgpio
exec .venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8001 \
  --reload --reload-dir backend --reload-include "*.json" --reload-include "*.mjs" --reload-include "*.sql"
'
fi
