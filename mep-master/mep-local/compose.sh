#!/bin/sh
set -eu
base=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$base"
# Use an isolated CLI configuration when one has been prepared for this lab.
if [ -z "${MEP_DOCKER_CONFIG:-}" ] && [ -f "$base/.docker-cli/config.json" ]; then
  MEP_DOCKER_CONFIG="$base/.docker-cli"
fi
# Optional isolated CLI config for machines with broken per-user buildx symlinks.
if [ -n "${MEP_DOCKER_CONFIG:-}" ]; then
  set -- docker --config "$MEP_DOCKER_CONFIG" compose --env-file "${MEP_ENV_FILE:-.env}" "$@"
else
  set -- docker compose --env-file "${MEP_ENV_FILE:-.env}" "$@"
fi
exec "$@"
