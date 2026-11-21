#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
test -s "$here/.local/public.pem" || { echo 'Run prepare.py first' >&2; exit 1; }
export JWT_PUBLIC_KEY="$(cat "$here/.local/public.pem")"

applcm_files=(
  -f "$root/mecm-applcm-master/applcm-local/compose.yaml"
)
if docker network inspect minikube >/dev/null 2>&1 && \
   test -f "$root/k8s-infra-guide/compose.applcm-minikube.yaml"; then
  applcm_files+=( -f "$root/k8s-infra-guide/compose.applcm-minikube.yaml" )
fi
applcm_files+=( -f "$here/compose.applcm-auth.yaml" )
docker compose --project-directory "$root/mecm-applcm-master/applcm-local" \
  "${applcm_files[@]}" up -d --build --no-deps lcmcontroller k8splugin
docker compose --project-directory "$root/mecm-apprulemgr-master/apprulemgr-local" \
  -f "$root/mecm-apprulemgr-master/apprulemgr-local/compose.yaml" \
  -f "$here/compose.apprulemgr-auth.yaml" up -d --build --no-deps apprulemgr

echo 'MECM services rebuilt with User Management JWT public key.'
