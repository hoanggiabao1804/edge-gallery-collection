# Kiểm chứng local

Đã build thành công image của LCM, Resource, K8s plugin, OS plugin. PostgreSQL healthy. `GET /lcmcontroller/v1/health` trả 200; `GET /rescontroller/v1/health` trả 200; `GET /lcmcontroller/v1/mep/services` trả 200 với danh sách MEP thực, có `mec-hello-app`. OpenStack plugin log xác nhận mở gRPC trên 8234.

Kiểm lại sau khi start:

```bash
cd ~/Documents/mec/edge_gallery/mecm-applcm-master/applcm-local
docker compose config --quiet
docker compose ps
curl -fsS http://127.0.0.1:38094/lcmcontroller/v1/health
curl -fsS http://127.0.0.1:38098/rescontroller/v1/health
curl -fsS http://127.0.0.1:38094/lcmcontroller/v1/mep/services
docker compose logs --tail=80 lcmcontroller rescontroller k8splugin osplugin
```

Health/TCP không xác minh luồng deploy app vào Kubernetes/OpenStack. Các route cần token MECM hoặc hạ tầng thực được liệt kê nhưng chưa xác thực end-to-end trong [API-TEST-CHECKLIST.md](API-TEST-CHECKLIST.md). Token MEP Agent không thay thế token MECM.


## L11 `/v1/hosts` sau patch (2026-11-15)

Trước patch, dùng JWT hợp lệ từ User Management: L11 trả HTTP 400 và body gồm nhiều JSON nối nhau (`"Tenant id is invalid"`, `retCode: 31009`, danh sách host). `GetMecHostByCond` đã cố lấy `:tenantId` dù route L11 không có path param này.

Đã build lại **riêng** `lcmcontroller` với `patches/lcmcontroller-host-list.patch` và khởi động container cùng override JWT/Kubernetes hiện có. Kiểm thử trực tiếp trên host bằng token User Management mới cấp (không in token/mật khẩu):

| Kiểm tra | Kết quả |
|---|---|
| L11 `GET /v1/hosts` | HTTP 200, body là một JSON array hợp lệ, có 1 host `192.168.49.2` (Minikube) |
| L10 `GET /v1/tenants/:tenantId/hosts` | HTTP 200, JSON array hợp lệ, có host Minikube |
| L11 với JWT sai | HTTP 401, một JSON lỗi hợp lệ |
| L10 với tenant ID không phải UUID | HTTP 400, một JSON lỗi hợp lệ |

L11 không có tenant ID trong URL nên trả các host admin dùng chung theo logic lọc hiện có; L10 dùng URL tenant để trả host của tenant và host admin dùng chung. Nếu DB chưa có host, endpoint vẫn trả 404 theo hành vi cũ. Build không sửa source gốc và không reset volume PostgreSQL.


## L18 → L17 sau patch (2026-11-15)

Trước patch, L18 với `hostIp=192.168.49.2` và JWT hợp lệ trả HTTP 500, `retCode=31503`, gRPC `InvalidArgument desc = hostIp is invalid`. LCM đã đọc `hostIp` hợp lệ, nhưng `PluginAdapter.RemoveConfig` truyền `host, tenantId` vào `ClientGRPC.RemoveConfig(ctx, tenantId, hostIP, token)`, khiến plugin nhận UUID tenant ở trường `HostIp`.

Đã build/recreate riêng `lcmcontroller` với `patches/lcmcontroller-remove-config.patch` và ba Compose file hiện dùng (AppLCM, Minikube, User Management auth). Kiểm thử trực tiếp bằng JWT mới từ User Management:

| Bước | Kết quả |
|---|---|
| L18 `DELETE /v2/tenants/:tenantId/configuration?hostIp=192.168.49.2` | HTTP 200, `retCode=0`, `Remove config is successful`; file kubeconfig biến mất khỏi plugin |
| L17 upload lại cùng file `.local/kubeconfig` | HTTP 200, `retCode=0`, `Upload config is successful`; file kubeconfig được khôi phục trong plugin |

Trạng thái cuối: kubeconfig vẫn có ở plugin để phục vụ các bước tiếp theo. Source gốc và volume PostgreSQL không bị sửa/xóa.

## L20/L22 MEC hello trên Minikube (2026-11-15)

Lần thử đầu với instance `ce7a8b42-3c50-4313-8d48-7afed2f28d3a` trả hai JSON nối nhau: lỗi gốc 31202 do plugin không tìm thấy kubeconfig, rồi lỗi rollback 31602 do LCM gọi nhầm `mepserver:80`. Log xác nhận L17 từng upload thành công, nhưng plugin đã được recreate sau đó và thư mục config rỗng. LCM đã tạo bản ghi instance trước khi gRPC thất bại. Xác minh không có workload/service cho ID lỗi; đã gọi MEP `AppInstanceTermination` qua cổng 8088 (HTTP 200) và xóa riêng bản ghi mồ côi ở LCM DB sau khi sao lưu vào `/tmp/applcm-failed-instance-ce7a8b42.json`.

Đã chuyển CSAR L19/L31 và kubeconfig hợp lệ sang volume `lcm-packages`/`k8s-artifacts`, sửa `MEP_PORT=8088`, rồi recreate riêng LCM và K8s plugin với đầy đủ overlay Minikube/JWT. Cả hai container healthy; kiểm tra file package và kubeconfig sau recreate đạt. `check-readiness.sh` xác nhận Minikube Ready và TCP tới API `192.168.49.2:8443`.

Chart CSAR ban đầu deploy thành công nhưng L22 trả `pods: null` vì thiếu nhãn `app`/`svc` mà K8s plugin tra cứu. Đã sửa chart local, build lại CSAR, terminate instance thử nghiệm cũ bằng L21 (HTTP 200), rồi chạy lại chuỗi:

| Bước | Kết quả |
|---|---|
| L19 | HTTP 200, package mới `e249bf6d540446238610035d3f3ee5e34864bb1ed0b14891b26606bd99b3183a` |
| L31/L32 | HTTP 200, host `192.168.49.2` có trạng thái `Distributed` |
| L20 | HTTP 200, instance mới `447fba64-e0f0-4f04-8dcf-854d60a40e52` |
| L22 | HTTP 200, Pod `Running`, Service `mec-hello-app` ClusterIP:8080 |
| Kubernetes/Helm | Release `mec-hello-app` ở namespace `default`, Deployment 1/1, Pod Ready; HTTP `/health` và `/api/hello` từ trong Pod đều thành công |

L22 có thể để trống CPU/RAM khi metrics-server chưa cấp metric; đó không làm thay đổi trạng thái Pod/Service. Instance mới hiện **đang chạy** để tiếp tục demo; dùng L21 với ID mới khi muốn terminate. CSAR không tự đăng ký HTTP service vào MEP; việc đăng ký/discovery vẫn là luồng MP1 riêng.

## L24 capability MEP qua AppLCM (2026-11-16)

Trước khi sửa Compose, L24 gọi `mep-mm5.mep:8088/mepcfg/mec_platform_config/v1/capabilities` và nhận `connect: connection refused`; AppLCM chuyển lỗi này thành HTTP 500 `retCode=31022`. Proxy MM5 chỉ lắng nghe cổng 80 và chuyển tiếp tới `mepserver:8088`. Đã đặt `MEP_SERVER=mep-mm5.mep`, `MEP_PORT=80` trong Compose, validate cả ba file Compose (base, Minikube, JWT) và recreate riêng `lcmcontroller`; không sửa source/DB/volume.

Sau recreate, `lcmcontroller` healthy; gọi trực tiếp MEP MM5 từ container trả HTTP 200 với hai capability. Lấy JWT MECM mới từ User Management BE rồi gọi **L24 qua AppLCM** với header `access_token`: HTTP 200, hai capability `mec-hello-app` (`ACTIVE` và `SUSPENDED`). **L25** với ID `4bbbf7d83e153bfe1574baaace5ae7fb` cũng trả HTTP 200 và đúng capability `mec-hello-app`. Chưa chạy lại luồng L20/L21 sau thay đổi này; `mm5.conf` chuyển tiếp mọi path/method qua cùng proxy nên đường `AppInstanceTermination` vẫn trỏ tới MEP server.
