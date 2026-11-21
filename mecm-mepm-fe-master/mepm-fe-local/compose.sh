#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -f .env ]]; then cp .env.example .env; fi
if [[ ${1:-} == up ]]; then
  python3 preflight.py
fi
exec docker compose "$@"
