# EdgeGallery local lab — thứ tự triển khai

Repo này ghép **MEP**, các backend **MEPM/MECM**, **User Management**, **AppStore** và một MEC host **Minikube**. Backend/FE chạy bằng Docker Compose trên host; chỉ MEC app demo được cài thành workload Kubernetes. Mỗi stack có hướng dẫn chi tiết trong thư mục `*-local`; trang này chỉ là lộ trình để khởi động đúng dependency và kiểm tra từng chặng. Xem [sơ đồ tổng thể](diagrams/01-overall-architecture.md) và [chỉ mục Mermaid](diagrams/README.md).

## Dừng và chạy lại lab đã triển khai

Xem [hướng dẫn script lifecycle](scripts/README.md). `stop` giữ container để hạn chế đổi IP; `down` gỡ container Compose nhưng giữ volume/image. Script lưu danh sách stack hiện có và giữ các override JWT/Minikube; mặc định cũng stop/start profile Minikube cũ.

```bash
cd ~/Documents/mec/edge_gallery
python3 scripts/lab.py status
python3 scripts/lab.py stop --dry-run  # xem trước
python3 scripts/lab.py stop            # nghỉ lab hằng ngày
./scripts/lab-up.sh                   # chạy lại
# Hoặc: ./scripts/lab-down.sh         # down Compose, giữ dữ liệu volume
```

Các lệnh chỉ quản lý stack EdgeGallery trong snapshot, không dừng project Docker khác. Khi thêm stack/đổi override, chạy `python3 scripts/lab.py snapshot` lúc các container cần quản lý đã tồn tại. Sau `down/up`, kiểm tra lại IP MEPM proxy/Minikube và bản ghi Inventory theo [scripts/README.md](scripts/README.md).

## 1. Chuẩn bị chung

Trên host cần Docker Engine + Compose v2, Python 3, OpenSSL, `minikube`, `kubectl`, dung lượng/RAM đủ cho nhiều image Java/Go và cluster. Trước khi build, kiểm `df -h /`, `free -h`, `docker compose version`, `minikube version`, `kubectl version --client`. Không xóa volume PostgreSQL hoặc xoay khóa JWT chỉ để khởi động lại: dữ liệu và credential cũ sẽ không tự khớp giá trị mới trong `.env`.

Nếu làm **từ đầu**, khởi tạo Minikube trước để nó giữ IP trong Docker network `minikube`:

```bash
cd ~/Documents/mec/edge_gallery/k8s-infra-guide
minikube start -p minikube --driver=docker --container-runtime=containerd --cpus=2 --memory=4096 --kubernetes-version=v1.35.1
kubectl --context=minikube get nodes -o wide
minikube -p minikube ip
```

Chỉ làm **bước 1** của [hướng dẫn Minikube](k8s-infra-guide/README.md) ở đây. Các bước nối `k8splugin`, export kubeconfig, image và test thực hiện sau khi backend đã chạy. Nếu cluster **đã tồn tại nhưng đang dừng**, xem [mục xử lý trùng IP](k8s-infra-guide/README.md#6-khởi-động-lại-cluster-khi-docker-báo-trùng-địa-chỉ) trước `minikube start`; không `minikube delete` như bước restart mặc định.

## 2. Khởi động các Compose project theo dependency

Mỗi lệnh trong bảng dùng đường dẫn tuyệt đối đến thư mục stack; sau `up`, kiểm trạng thái và chạy smoke test theo README của chính stack rồi mới sang hàng tiếp. Lệnh là **lần khởi tạo mới**; với môi trường có dữ liệu, giữ `.env`/secret/volume cũ. Trước bước Inventory, APM, AppO và AppStore BE, nếu chưa có `.env` thì copy `.env.example` thành `.env`, đặt mật khẩu DB riêng rồi mới `up`; **đừng đổi mật khẩu `.env` khi volume DB đã có dữ liệu**. Các README tương ứng chỉ rõ biến nào cần điền.

| Bước | Thành phần và tài liệu chi tiết | Thao tác chính | Vì sao trước bước sau |
|---|---|---|---|
| 1 | [MEP](mep-master/mep-local/README.md) | `cd ~/Documents/mec/edge_gallery/mep-master && python3 mep-local/prepare.py && cp -n mep-local/.env.example mep-local/.env && sh mep-local/compose.sh build && sh mep-local/compose.sh up -d --wait --wait-timeout 240` | Tạo Kong, MEPAuth, MEPServer/MM5, DNS, NTP và dependency; AppLCM/AppRuleMgr cần MM5. |
| 2 | [MECM AppLCM](mecm-applcm-master/applcm-local/README.md) | `cd ~/Documents/mec/edge_gallery/mecm-applcm-master/applcm-local && ./compose.sh up -d --build` | Tạo LCM/ResController/K8s plugin/OS plugin và network cho MEPM proxy. |
| 3 | [MECM AppRuleMgr](mecm-apprulemgr-master/apprulemgr-local/README.md) | `cd ~/Documents/mec/edge_gallery/mecm-apprulemgr-master/apprulemgr-local && ./compose.sh up -d --build` | Cần MEP MM5; tạo network còn lại cho MEPM proxy. |
| 4 | [User Management BE](user-mgmt-master/user-mgmt-local/README.md) | `cd ~/Documents/mec/edge_gallery/user-mgmt-master/user-mgmt-local && python3 prepare.py && ./compose.sh up -d --build` | Cung cấp JWT, public key và Service Center cho các backend MECM/AppStore. |
| 5 | [Nối JWT vào AppLCM/AppRuleMgr](user-mgmt-master/user-mgmt-local/README.md#chạy) | `cd ~/Documents/mec/edge_gallery/user-mgmt-master/user-mgmt-local && ./connect-mecm.sh` | Rebuild controller/plugin/rule với public key; nếu network Minikube đã tồn tại, script giữ override K8s cho plugin. |
| 6 | [Inventory + MECM North](mecm-inventory-master/inventory-local/README.md) | `cd ~/Documents/mec/edge_gallery/mecm-inventory-master/inventory-local && ./compose.sh up -d --build` | Cần User Management/Service Center và hai network MEPM; tạo Inventory, North, `mepm-proxy`. |
| 7 | [MECM APM](mecm-apm-master/apm-local/README.md) | `cd ~/Documents/mec/edge_gallery/mecm-apm-master/apm-local && ./compose.sh up -d --build` | Cần Inventory/Service Center; quản lý package riêng của APM. |
| 8 | [MECM AppO](mecm-appo-master/appo-local/README.md) | `cd ~/Documents/mec/edge_gallery/mecm-appo-master/appo-local && ./compose.sh up -d --build` | Cần Inventory, APM và MEPM proxy để điều phối instance. |
| 9 | [AppStore BE](appstore-be-master/appstore-local/README.md) | `cd ~/Documents/mec/edge_gallery/appstore-be-master/appstore-local && ./compose.sh up -d --build` | Cần network Inventory/North và User Management; có DB/volume riêng. |
| 10 | [AppStore FE](appstore-fe-master/appstore-fe-local/README.md) | `cd ~/Documents/mec/edge_gallery/appstore-fe-master/appstore-fe-local && ./compose.sh up -d --build` | Cần AppStore BE và User Management BE để proxy API và lấy JWT. |
| 11 | [User Management FE](user-mgmt-fe-master/user-mgmt-fe-local/README.md) | `cd ~/Documents/mec/edge_gallery/user-mgmt-fe-master/user-mgmt-fe-local && ./compose.sh up -d --build` | Giao diện quản lý tài khoản, chỉ cần User Management BE. |
| 12 | [MEPM FE](mecm-mepm-fe-master/mepm-fe-local/README.md) | `cd ~/Documents/mec/edge_gallery/mecm-mepm-fe-master/mepm-fe-local && ./compose.sh up -d --build` | Giao diện legacy proxy AppLCM/ResController/AppRuleMgr. |

Các bước 10–12 là **giao diện tùy chọn** nếu chỉ dùng Postman. Bạn có thể chạy chúng ngay sau backend tương ứng; đặt ở cuối để lỗi UI không che lỗi backend. `mecm-fe-master/` và `mep-agent-master/` hiện không phải Compose project bắt buộc của lộ trình này; MEP Agent chỉ cần nếu muốn tích hợp đăng ký/tìm service từ app thay thao tác Postman thủ công.

## 3. Hoàn tất đường mạng Minikube và thử app

Sau bước 5, làm [Minikube bước 2–3](k8s-infra-guide/README.md): kiểm `k8splugin` thuộc network `minikube` **và** vẫn nhận `JWT_PUBLIC_KEY`; export `.local/kubeconfig`. Khi recreate plugin, luôn dùng cùng ba Compose file AppLCM base + `compose.applcm-minikube.yaml` + `compose.applcm-auth.yaml`; chỉ dùng base sẽ mất mạng/JWT. Với Kong, dùng [override MEP–Minikube](k8s-infra-guide/TESTING.md#m1-mep--app-trong-k8s) sau khi network tồn tại; chạy lại Kong với hai Compose file MEP base + `compose.mep-minikube.yaml` để giữ kết nối NodePort.

Build image/demo CSAR theo [mec-apps](mec-apps/README.md) và [CSAR guide](mec-apps/csar/README.md), `minikube image load mec-hello-app:local`, rồi kiểm pod smoke theo [K8s guide](k8s-infra-guide/README.md#4-thử-app-trong-k8s-trước-khi-thử-applcm). `hostIp` cho MEC host = `minikube ip`; `mepmIp` để đăng ký I36 là IP **mepm-proxy** từ [get-mepm-ip.sh](mecm-inventory-master/inventory-local/get-mepm-ip.sh), `mepmPort=8080`. Hai IP không thay thế nhau. Plugin Helm/client-go của AppLCM cũ hơn Kubernetes Minikube hiện đại; nếu L20 lỗi, xem phần tương thích/diagnostics trong [K8s guide](k8s-infra-guide/README.md), không coi healthcheck là bằng chứng instantiate thành công.

Để demo **đường AppLCM trực tiếp đã có checklist**, dùng [K8s TESTING](k8s-infra-guide/TESTING.md) và [sơ đồ 08](diagrams/08-tenant-onboarding-and-deploy.md): U02 lấy MECM JWT/`tenantId` → L08 tạo host → L17 upload kubeconfig → L19 upload CSAR → L31 distribute → L20 instantiate → L22/kubectl kiểm instance/Pod/NodePort. Sau đó dùng MEP A02/P02/P07/P12 theo [sơ đồ 09](diagrams/09-service-registration-and-consumption.md), với **MEP token riêng** cho provider/consumer. P02 đăng ký service, không tạo workload; subscription thuộc consumer app ID và callback phải reachable.

Để demo **đường tích hợp Inventory → APM → AppO**, trước hết đăng ký MEPM/host và kiểm proxy (I36/I22), đưa gói vào APM bằng AP01 hoặc AP03, kiểm package, rồi AO01/AO02 để tạo và instantiate. Xem [sơ đồ 15](diagrams/15-integrated-package-to-instance.md) và README từng repo. Đây là đường có thêm điều kiện dữ liệu/role/async workflow, **chưa được chứng minh end-to-end chỉ bằng healthcheck**. `appPackageId` của APM khác `packageId` do L19 của AppLCM cấp; không trộn hai bộ Postman. AppStore publish/test còn phụ thuộc ATP, file repository và quyền `APPSTORE_*`; AppStore FE chạy được không có nghĩa chuỗi publish/deploy đã hoàn tất.

## 4. Cổng kiểm tra nhanh và ranh giới auth

| Thành phần | Host URL kiểm tra |
|---|---|
| MEPServer / MEPAuth | `http://127.0.0.1:28088/health` / `http://127.0.0.1:28090/health` |
| AppLCM / ResController / AppRuleMgr | `http://127.0.0.1:38094/lcmcontroller/v1/health` / `http://127.0.0.1:38098/rescontroller/v1/health` / `http://127.0.0.1:38096/apprulemgr/v1/health` |
| User Management BE | `http://127.0.0.1:38067/health` |
| Inventory / North / APM / AppO | `http://127.0.0.1:38093/inventory/v1/health` / `http://127.0.0.1:38103/north/v1/health` / `http://127.0.0.1:38092/apm/v1/health` / `http://127.0.0.1:38091/appo/v1/health` |
| AppStore BE / FE | `http://127.0.0.1:38099/health` / `http://127.0.0.1:38198/healthz` |
| User Management FE / MEPM FE | `http://127.0.0.1:38068/` / `http://127.0.0.1:38200/` |

`mecmToken` là JWT từ User Management U02, gửi raw trong header `access_token` cho MECM. AppStore cần JWT **cùng issuer** nhưng role `APPSTORE_*` phù hợp. User Management FE dùng cookie session/CAPTCHA; MEPM FE hiện vẫn login `name/key` qua AppLCM. MEPAuth cấp token/AK-SK **khác** cho Mp1. Không dùng một token cho tất cả API. Mật khẩu admin trong DB User Management trên máy này đã khác `.env` seed cũ; dùng credential hiện hành, không reset DB để chỉ lấy token. Kiểm từng endpoint bằng checklist/Postman tại thư mục local của service tương ứng.
