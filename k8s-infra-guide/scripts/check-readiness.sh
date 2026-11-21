#!/usr/bin/env bash
set -euo pipefail

printf 'Dung lượng Linux: '
df -h / | tail -1
printf '\nMinikube:\n'
minikube -p minikube status
printf '\nNode:\n'
kubectl --context=minikube get nodes -o wide
printf '\nPod hệ thống:\n'
kubectl --context=minikube get pods -n kube-system
printf '\nNetwork Docker:\n'
docker network inspect minikube --format '{{.Name}} {{.Id}}' >/dev/null
docker inspect applcm-local-k8splugin-1 --format '{{range $name, $_ := .NetworkSettings.Networks}}{{$name}} {{end}}'

api_ip="$(minikube -p minikube ip)"
printf '\nKết nối từ k8splugin tới API %s:8443: ' "$api_ip"
docker exec applcm-local-k8splugin-1 python3 -c \
  'import socket,sys; s=socket.socket(); s.settimeout(3); rc=s.connect_ex((sys.argv[1],8443)); s.close(); print("OK" if rc == 0 else "FAIL"); sys.exit(0 if rc == 0 else 1)' \
  "$api_ip"
printf '\nKiểm tra mạng hoàn tất. Việc chạy Helm/AppLCM cần kiểm thử riêng.\n'

