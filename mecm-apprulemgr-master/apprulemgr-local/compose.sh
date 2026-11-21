#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
python3 prepare.py
docker compose -f compose.yaml "$@"
