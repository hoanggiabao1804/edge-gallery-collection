#!/usr/bin/env bash
set -euo pipefail
proxy=inventory-local-mepm-proxy-1
ip=$(docker inspect --format '{{index .NetworkSettings.Networks "inventory-local_inventory" "IPAddress"}}' "$proxy")
if [[ -z "$ip" ]]; then echo "MEPM proxy chưa chạy" >&2; exit 1; fi
printf '%s\n' "$ip"
