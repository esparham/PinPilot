#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/frontend"
if [[ ! -x node_modules/.bin/nuxt ]]; then
  echo "Run npm ci in frontend/ first." >&2
  exit 1
fi

export NUXT_DEV_BACKEND_URL="${NUXT_DEV_BACKEND_URL:-http://127.0.0.1:8000}"
exec npm run dev -- "$@"
