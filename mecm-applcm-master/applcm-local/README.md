# MECM App LCM local

Thư mục này chạy bốn module trong `mecm-applcm-master`: LCM Controller (HTTP), Resource Controller (HTTP), Kubernetes plugin (gRPC) và OpenStack plugin (gRPC). PostgreSQL tạo database riêng cho từng module. Source gốc không bị sửa; Docker build chỉ áp dụng patch lên bản sao source trong image.

Sơ đồ triển khai và luồng liên repo: [AppLCM](../../diagrams/03-applcm-local.md), [tổng thể](../../diagrams/01-overall-architecture.md), [quy trình tenant deploy app](../../diagrams/08-tenant-onboarding-and-deploy.md).

## Yêu cầu

- Docker Engine + Compose v2, Python 3 trên host, mạng để tải image/dependency khi build lần đầu.
- `mep-master/mep-local` cùng cấp đã chạy. LCM dùng network `mep-local_mep`, DNS `mep-mm5.mep` và chứng chỉ `mep-master/mep-local/secrets/gateway.crt`.
- Cụm Kubernetes hoặc OpenStack thật và MECM user-management chỉ cần khi thử luồng instantiate/terminate, tạo VM, image, network. Compose này không tự tạo các hệ thống đó. LCM gọi MEP MM5 qua `mep-mm5.mep:80`, còn endpoint rollback `AppInstanceTermination` qua `mepserver:8088`.

## Chạy lần đầu

```bash
cd ~/Documents/mec/edge_gallery/mecm-applcm-master/applcm-local
python3 prepare.py
docker compose config --quiet
docker compose up -d --build
docker compose ps
```

Có thể dùng `./compose.sh up -d --build` để tự chạy `prepare.py` trước. `.env` được tạo với mật khẩu DB ngẫu nhiên, quyền 0600; không chia sẻ file này.

| Thành phần | Địa chỉ từ host | Địa chỉ trong Compose |
|---|---|---|
| LCM Controller | `http://127.0.0.1:38094` | `lcmcontroller:8094` |
| Resource Controller | `http://127.0.0.1:38098` | `rescontroller:8098` |
| K8s plugin | không publish | `k8splugin:8095` (gRPC) |
| OS plugin | không publish | `osplugin:8234` (gRPC) |
| PostgreSQL | không publish | `postgres:5432` |

## Kiểm tra nhanh

```bash
curl -i http://127.0.0.1:38094/lcmcontroller/v1/health
curl -i http://127.0.0.1:38098/rescontroller/v1/health
curl -i http://127.0.0.1:38094/lcmcontroller/v1/mep/services
```

Request thứ ba xác nhận LCM gọi được MEP: nếu MEP đã đăng ký `mec-hello-app`, response phải có `serName` này. Health/TCP chỉ chứng minh process đang chạy, chưa chứng minh deploy app vào Kubernetes/OpenStack thành công.

Đọc [DEPLOYMENT-WALKTHROUGH.md](DEPLOYMENT-WALKTHROUGH.md) để hiểu từng phần Compose/Dockerfile, [API-TEST-CHECKLIST.md](API-TEST-CHECKLIST.md) để map Postman, [VALIDATION.md](VALIDATION.md) để kiểm tra và [SOURCE-CHANGES.md](SOURCE-CHANGES.md) để xem patch.

## Dừng và chạy lại

Với môi trường hiện tại đã nối Minikube và User Management, chạy lại bằng đầy đủ overlay:

```bash
cd ~/Documents/mec/edge_gallery/k8s-infra-guide
export JWT_PUBLIC_KEY="$(cat ../user-mgmt-master/user-mgmt-local/.local/public.pem)"
docker compose --env-file ../mecm-applcm-master/applcm-local/.env \
  -f ../mecm-applcm-master/applcm-local/compose.yaml \
  -f compose.applcm-minikube.yaml \
  -f ../user-mgmt-master/user-mgmt-local/compose.applcm-auth.yaml up -d
```

`docker compose down` giữ các volume `postgres-data`, `lcm-packages` và `k8s-artifacts`. Hai volume mới giữ CSAR sau L19, package đã phân phối sau L31 và kubeconfig sau L17 qua các lần recreate. Nếu đã tích hợp Minikube/User Management, khi chạy lại phải dùng **cả ba file Compose** (base + `k8s-infra-guide/compose.applcm-minikube.yaml` + `user-mgmt-local/compose.applcm-auth.yaml`) và `JWT_PUBLIC_KEY` như [hướng dẫn hạ tầng](../../k8s-infra-guide/README.md); chỉ dùng base Compose sẽ mất network Minikube/JWT ở container mới. Không dùng `down -v`: lệnh đó xóa cả DB lẫn package/kubeconfig. Đừng đổi mật khẩu `.env` khi volume DB đã tồn tại nếu chưa đổi tương ứng trong PostgreSQL.
