# Phạm vi thay đổi

Không sửa source của `mep-master`, `mecm-applcm-master`, `mecm-apprulemgr-master`, `mecm-mepm-fe-master` hoặc `mec-apps`.

`compose.applcm-minikube.yaml` là Compose override đặt trong thư mục này; khi chạy nó chỉ thêm network `minikube` cho container `k8splugin`. File `manifests/mec-hello-smoke.yaml` chỉ tạo workload thử nghiệm khi bạn tự `kubectl apply`. Kubeconfig xuất ra `.local/` trên máy bạn khi bạn tự chạy script, và `.gitignore` loại trừ thư mục này.

