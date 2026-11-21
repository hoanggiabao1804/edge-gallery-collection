# Kế hoạch kiểm thử theo lớp

Chạy kiểm thử từ thấp đến cao, ghi lại HTTP status **và nội dung response**. Cluster/pod thành công chỉ xác nhận hạ tầng; kiểm thử AppLCM và MEP là các cổng riêng. Các request đã có ID trong [checklist AppLCM](../mecm-applcm-master/applcm-local/API-TEST-CHECKLIST.md); không tạo bộ ID thứ hai gây nhầm lẫn.

| Cổng | Bài thử | Bằng chứng đạt |
|---|---|---|
| K1 | `minikube status`, `kubectl get nodes,pods -A` | Node `Ready`, pod hệ thống `Running` |
| K2 | `./scripts/check-readiness.sh` | `k8splugin` và API Kubernetes nối TCP được; nếu FAIL, kiểm tra Compose override |
| K3 | Manifest MEC hello ở README, `GET /health`, `GET /api/hello` qua port-forward | Pod Ready và HTTP trả nội dung của app Python |
| A1 | AppLCM L01, R01, L02 | LCM/resource healthy; L02 trả dữ liệu MEP thật |
| A2 | L08/L10 và L17 | Host K8s thật được lưu; cấu hình được upload vào plugin |
| A3 | L19 → L31 → L20 → L22 | Package hợp lệ được phân phối và AppLCM báo instance, pod/Helm release xuất hiện |
| M1 | Gọi app trong K8s và kiểm tra MEP service discovery | Chỉ đạt khi app/agent trong K8s có kết nối và đăng ký tới MEP bằng địa chỉ truy cập được |

## K1–K3: cluster và MEC app độc lập

Chạy các lệnh trong [README](README.md). Trong Postman, tạo hai GET không auth:

```text
GET http://127.0.0.1:18083/health
GET http://127.0.0.1:18083/api/hello
```

Chúng chỉ hoạt động khi terminal `kubectl port-forward` còn chạy. Kỳ vọng `/health` có `status: UP`, `/api/hello` có `message: Hello from a MEC app`. Nếu pod `ErrImageNeverPull`, chạy lại `minikube image load mec-hello-app:local` và kiểm tra đúng image/tag. Không đổi `imagePullPolicy` sang `Always` vì tag `:local` không tồn tại trên registry công khai.

## A1: AppLCM ↔ MEP đang chạy

Import collection và environment từ `mecm-applcm-master/applcm-local/postman/`, chạy L01, R01, L02. MEP và MEPM FE vẫn chạy bằng Compose trên host; chúng không nằm trong Minikube. L02 có thể trả HTTP 200 kèm body lỗi upstream, nên kiểm tra `retCode`/dữ liệu theo script smoke hiện có.

## A2: host và kubeconfig qua Postman

Lấy IP hiện tại bằng `minikube -p minikube ip`; điền `{{hostIp}}` bằng **IP này**, không dùng `127.0.0.1`, IP máy host hay `Service ClusterIP`. Với AppLCM đã kết nối User Management BE, chạy U01–U02 để lấy `mecmToken`; đặt `tenantId` bằng chính `userId` trong response U02 và giữ cặp token/tenant này cho cả chuỗi test. Không tạo UUID tenant ngẫu nhiên vì token và tenant phải khớp. Trong Postman dùng `{{lcmBase}} = http://127.0.0.1:38094/lcmcontroller`.

**L08** — `POST {{lcmBase}}/v1/tenants/{{tenantId}}/hosts`, body JSON mẫu:

```json
{
  "mechostIp": "{{hostIp}}",
  "mechostName": "minikube",
  "zipCode": "100000",
  "city": "Hanoi",
  "address": "local-lab",
  "affinity": "local",
  "coordinates": "",
  "vim": "k8s",
  "origin": "MEPM",
  "hwcapabilities": []
}
```

Sau đó **L10** — `GET {{lcmBase}}/v1/tenants/{{tenantId}}/hosts` phải thấy `mechostIp` đúng `{{hostIp}}` và `vim` là `k8s`.

**L17** — Trước tiên chạy `cd k8s-infra-guide && ./scripts/export-kubeconfig.sh`; script tạo `.local/kubeconfig` từ context Minikube, nhúng CA/client certificate/key và kiểm tra đọc được node. `POST {{lcmBase}}/v2/tenants/{{tenantId}}/configuration`: Body → `form-data`, `hostIp` (Text) = `{{hostIp}}`, `configFile` (File) = `.local/kubeconfig`. Giữ **tên file không có đuôi**; source từ chối filename có extension. Để Postman tự đặt multipart `Content-Type`. Collection đã gắn pre-request `guard-mecm-token.js` để gửi header `access_token: {{mecmToken}}` (JWT raw, không thêm `Bearer`). K8s plugin với patch xác thực hiện tại **từ chối token rỗng**; dùng token U02 thật.

Khi L17 thành công, kiểm tra file tồn tại mà **không in private key**:

```bash
docker exec applcm-local-k8splugin-1 test -s "/usr/app/artifacts/config/{{tenantId}}/{{hostIp}}"
```

Trong lệnh shell trên, thay `{{tenantId}}` và `{{hostIp}}` bằng giá trị thật; shell không hiểu biến Postman. L17 thành công chỉ chứng minh nhận file, không chứng minh Helm 3.3 giao tiếp được với Kubernetes 1.35.

## A3: gói CSAR và instantiate thực

Chỉ bắt đầu sau K1–K3 và A1–A2. Build gói của chính app Python bằng `python3 mec-apps/csar/build.py`, rồi chọn `mec-apps/dist/mec-hello-app.csar` cho L19. Xem [hướng dẫn CSAR](../mec-apps/csar/README.md) để chuẩn bị image, giải thích từng thành phần và thao tác Postman. `k8splugin` đọc chart và mô tả image từ gói; lúc instantiate, `lcmcontroller` đọc AppD và gọi MEP để tạo app auth/AK-SK. Vì plugin chưa tự load image, phải đưa `mec-hello-app:local` vào Minikube trước L20. File `mec-apps/Dockerfile` hoặc manifest smoke riêng lẻ không phải CSAR.

Thứ tự Postman:

1. **L19** upload CSAR cho cùng `tenantId`; lấy `data.packageId` thật từ response, không tự đặt một ID chưa có trong DB.
2. **L31** `POST {{lcmBase}}/v2/tenants/{{tenantId}}/packages/{{packageId}}` với JSON `{"hostIp":["{{hostIp}}"],"origin":"MEPM"}`; sau đó **L32** xem trạng thái package trên host. Nếu phân phối lỗi, xem log `lcmcontroller` và `k8splugin`, đặc biệt cấu trúc CSAR/SwImageDesc.
3. Tạo `appInstanceId` UUID mới. **L20** `POST {{lcmBase}}/v2/tenants/{{tenantId}}/app_instances/{{appInstanceId}}/instantiate`, JSON tối thiểu `{"hostIp":"{{hostIp}}","packageId":"{{packageId}}","appName":"mec-hello-app","origin":"MEPM","parameters":{}}`. AppD và MEP auth phải hợp lệ; nếu lỗi, không gọi pod smoke là instance của AppLCM.
4. **L22** query instance; đối chiếu với `kubectl --context=minikube -n default get pods,deploy,svc -l app.kubernetes.io/instance=mec-hello-app`. Service phải có `TYPE=NodePort` và `PORT(S)=8080:30081/TCP`; Pod phải Ready. Một response HTTP 200 riêng lẻ chưa đủ: phải thấy workload được tạo bởi AppLCM và app trả HTTP.
5. **L21** terminate instance khi đã kiểm chứng, rồi xác nhận workload tương ứng biến mất. Không xóa namespace/pod ngoài instance vừa tạo.

Để kiểm thử auth, dùng token U02 do User Management BE cấp và `tenantId` tương ứng; **không** dùng token `/mep-agent/v1/token` vì token agent chỉ phục vụ MP1. L17 đi qua K8s plugin có patch xác thực và không chấp nhận token rỗng.

## M1: MEP ↔ app trong K8s

Chart của `mec-apps/csar` tạo Service `NodePort` **cùng lúc L20 tạo instance**. `.mf` chỉ là metadata CSAR; cấu hình cổng nằm trong `chart/mec-hello-app/values.yaml` và `templates/service.yaml`. Đây là đường **Kong → app**. Việc **app/agent → MEP** để tự đăng ký là một đường khác; app Python hiện không tích hợp MEP Agent, nên bài thử này đăng ký service bằng Postman.

1. Sau khi Minikube chạy và L20 dùng CSAR mới đã thành công, xác nhận Service và HTTP từ host Linux:

   ```bash
   kubectl --context=minikube -n default get svc mec-hello-app -o wide
   kubectl --context=minikube -n default get endpoints mec-hello-app
   curl -fsS "http://$(minikube -p minikube ip):30081/api/hello"
   ```

   Service phải là `NodePort`, có `8080:30081/TCP` và endpoint Pod không rỗng. Nếu vẫn là `ClusterIP`, L20 đang dùng package cũ: tạo CSAR mới bằng `python3 mec-apps/csar/build.py`, L19/L31 phân phối package mới, L21 terminate instance cũ, rồi L20 với `appInstanceId` mới. Không dùng `kubectl patch` làm cách triển khai lâu dài vì nó làm Service chạy thực tế lệch chart mà AppLCM quản lý.

2. Gắn **chỉ Kong** vào network Docker `minikube` bằng overlay; làm sau khi network đã được Minikube tạo. Từ thư mục gốc `edge_gallery`:

   ```bash
   docker compose --env-file mep-master/mep-local/.env \
     -f mep-master/mep-local/compose.yaml \
     -f k8s-infra-guide/compose.mep-minikube.yaml config --quiet
   docker compose --env-file mep-master/mep-local/.env \
     -f mep-master/mep-local/compose.yaml \
     -f k8s-infra-guide/compose.mep-minikube.yaml up -d --no-deps kong-service
   docker exec mep-local-kong-service-1 wget -qO- http://minikube:30081/api/hello
   ```

   Lệnh `up` có thể recreate Kong trong ít giây; dùng cùng hai Compose file khi cần recreate Kong lần sau để giữ network này. Overlay vẫn giữ alias `mep-api-gw.mep` trên network `mep` của MEP. Nếu `wget` lỗi, kiểm tra `docker inspect mep-local-kong-service-1` có cả `mep-local_mep` và `minikube`, Pod Ready, endpoint của Service và NodePort 30081 chưa bị chiếm. Không dựa vào IP Pod vì IP này có thể đổi.

3. Trong Postman, đăng ký service MEP bằng **P02** cho app instance mới sau L20, với `transportInfo.endpoint.uris` là `["http://minikube:30081/api/hello"]`, `serName: "mec-hello-app"` và các trường khác theo [hướng dẫn P02](../mec-apps/POSTMAN-GUIDE.md#3-đăng-ký-service-của-app-p02). Dùng `appId` và token MEP thuộc **cùng instance mới**, không dùng token MECM U02 hay token app cũ. Nếu bộ AK/SK của L20 chưa được đưa cho client Postman, cần cấp/xác nhận credential MEP cho đúng `appInstanceId` trước khi chạy A02/P02; không tự giả định token cũ hợp lệ. P02 chỉ lưu route/discovery, không tạo workload.

4. P03/P07 phải tìm thấy service. Sau P02, gọi URL gateway do MEP trả về (Postman script lưu vào `serviceGatewayUrl`) với Bearer token MEP của cùng app và kiểm tra response `message: "Hello from a MEC app"`. Nếu có `502` từ Kong, thử lại lệnh `docker exec ... wget` ở bước 2 để tách lỗi mạng upstream khỏi lỗi token/route. URL `http://minikube:30081/...` chỉ là upstream nội bộ; client bên ngoài vẫn gọi URL của **Kong**.

MEP Kong hiện publish cổng host `8000/28443` chỉ trên `127.0.0.1`; overlay trên chỉ mở chiều Kong → app. Nó không khiến Pod tự gọi được `mep-api-gw.mep` hay tự đăng ký MEP. Không dùng `127.0.0.1:18083` từ `kubectl port-forward` làm URI đăng ký vì nó phụ thuộc terminal forward và trỏ sang bài thử smoke khác.

## Khi có lỗi

| Dấu hiệu | Kiểm tra đầu tiên |
|---|---|
| K2 TCP FAIL | `docker inspect applcm-local-k8splugin-1` có network `minikube` chưa; override có được dùng khi recreate không |
| L17 báo file invalid | Tên file có đuôi không; file đã `--flatten`; form-data key chính xác `configFile` |
| L17 trả 500/31202 | Đọc `/usr/app/log/k8splugin.log`; nếu `accessToken is invalid`, kiểm `JWT_PUBLIC_KEY` trong plugin và recreate bằng đủ ba Compose file (AppLCM + Minikube + auth). Upload L17 lại sau khi recreate. |
| L18 trả 500/31503, plugin báo `hostIp is invalid` | Đây là lỗi upstream đảo `hostIp` và `tenantId` khi gọi gRPC; build lại `lcmcontroller` với `applcm-local/patches/lcmcontroller-remove-config.patch`, sau đó thử L18 → L17. |
| L31 thất bại | Đúng `tenantId`/`packageId`/`hostIp`; CSAR chứa `Image/SwImageDesc.json` và chart tgz |
| L20 500/31202 `kubeconfig ... cannot be found` | Kiểm tra `/usr/app/artifacts/config/<tenantId>/<hostIp>` trong plugin. L17 phải dùng đúng cặp tenant/host; nếu file mất sau recreate, upload L17 lại. Compose hiện mount volume `k8s-artifacts` để giữ file. |
| L20 trả hai JSON, có 31602 với `mepserver:80` | 31202 là lỗi plugin ban đầu; 31602 là rollback MEP cũng thất bại vì cổng sai. Compose local hiện đặt `MEP_SERVER=mep-mm5.mep`, `MEP_PORT=80` để cả L24/L25 và rollback đi qua proxy MM5; recreate LCM bằng đầy đủ overlay JWT/Minikube nếu container vẫn giữ cấu hình cũ. ID lỗi có thể để lại bản ghi instance. |
| L20 lỗi Helm/Kubernetes API | Xem `/usr/app/log/k8splugin.log`; đối chiếu chính sách phiên bản Helm 3.3 ↔ K8s 1.35 |
| Pod chạy nhưng L02 không thấy service | Pod smoke chưa đăng ký MEP; kiểm tra đường mạng và quy trình đăng ký riêng |

