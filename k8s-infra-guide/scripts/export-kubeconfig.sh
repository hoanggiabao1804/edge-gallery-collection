#!/usr/bin/env bash
set -euo pipefail

guide_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
output_dir="$guide_dir/.local"
output_file="$output_dir/kubeconfig"
mkdir -p "$output_dir"
chmod 700 "$output_dir"
umask 077
tmp_file="$(mktemp "$output_dir/.kubeconfig.XXXXXX")"
trap 'rm -f "$tmp_file"' EXIT

# --flatten nhúng CA/client certificate/key; đường dẫn ~/.minikube không dùng được
# bên trong container k8splugin. Không in nội dung kubeconfig ra terminal.
kubectl config view --raw --flatten --minify --context=minikube > "$tmp_file"
kubectl --kubeconfig="$tmp_file" get node minikube >/dev/null
mv -f "$tmp_file" "$output_file"
chmod 600 "$output_file"
echo "Đã tạo $output_file (chứa private key; chỉ dùng tại máy local)."

