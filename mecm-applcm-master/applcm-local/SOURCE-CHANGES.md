# Thay đổi source khi build

Không file nào trong `lcmcontroller/`, `k8splugin/`, `rescontroller/`, `osplugin/` của checkout được sửa. Dockerfile copy source vào stage riêng rồi mới áp dụng patch.

| Patch | File trong image | Thay đổi | Lý do |
|---|---|---|---|
| `patches/lcmcontroller.patch` | `lcmcontroller/controllers/mep.go` | Annotation của `Subscribe()`: `@router /mep/kong_log` → `@router /mep/subscribe_statistic` | Đồng bộ tài liệu với route thực trong `routers/commentsRouter_controllers.go`; không đổi logic runtime. |
| `patches/lcmcontroller-host-list.patch` | `lcmcontroller/controllers/mechost.go` | L11 không đọc `tenantId` từ route `/v1/hosts`; handler dừng sau lỗi đọc tenant/DB/không có host | Trả về đúng một JSON và HTTP 200 cho danh sách host có role admin; L10 vẫn lọc theo tenant. |
| `patches/lcmcontroller-remove-config.patch` | `lcmcontroller/pkg/pluginAdapter/adapter.go` | L18 truyền `tenantId, hostIp` đúng thứ tự tham số của `ClientGRPC.RemoveConfig` | Tránh plugin nhận UUID tenant trong trường `HostIp` và báo `hostIp is invalid`. |

Không có patch cho ba module còn lại. `entrypoint.py` tạo config runtime và `Dockerfile.osplugin` copy `config-pro.ini` thành `config.ini` **trong image**. Nếu checkout có Git, có thể kiểm tra `git status --short` trước/sau build; source snapshot không có `.git` vẫn không bị sửa.

## Tích hợp User Management BE (2026-11-14)

`patches/lcmcontroller-auth.patch` và `patches/k8splugin-auth.patch` được áp dụng trong `Dockerfile.go` sau patch module cũ. Hai patch chỉ đổi `util/util.go` bên trong image: parse RSA public PEM, kiểm JWT valid rồi kiểm role/tenant; LCM còn sửa `IsAdminRole`. Public PEM được cấp bằng `user-mgmt-master/user-mgmt-local/compose.applcm-auth.yaml` qua `JWT_PUBLIC_KEY`. Source `lcmcontroller/` và `k8splugin/` trên host không đổi. Xem `../../user-mgmt-master/user-mgmt-local/SOURCE-CHANGES.md`.

## Cấu hình local cho L20 (2026-11-15)

Không thêm patch hay sửa source module. Lúc đầu đã đặt `MEP_SERVER=mepserver`, `MEP_PORT=8088` vì `mepserver` lắng nghe 8088 cho `AppInstanceTermination`; cấu hình này sau đó được sửa ở mục L24/L25 bên dưới vì truy vấn capability dùng hostname proxy cố định. Compose cũng mount volume `lcm-packages` và `k8s-artifacts` để CSAR/kubeconfig không mất khi recreate. Chart local trong `mec-apps/csar/` được thêm nhãn `app`/`svc` để L22 tìm Pod/Service.

## Sửa cấu hình L24/L25 (2026-11-16)

Không sửa source hay thêm patch. Cấu hình `MEP_SERVER=mepserver`, `MEP_PORT=8088` chỉ đúng cho đường terminate; L24/L25 ghép hostname `mep-mm5.mep` cố định với chính `MEP_PORT`, nên gọi nhầm `mep-mm5.mep:8088` và nhận `connect: connection refused` (`retCode=31022`). Compose hiện đặt `MEP_SERVER=mep-mm5.mep`, `MEP_PORT=80`: proxy Nginx ở cổng 80 chuyển tiếp cả truy vấn capability và `AppInstanceTermination` tới `mepserver:8088`. LCM được recreate với các override Minikube/JWT hiện có; DB và volume không đổi.
