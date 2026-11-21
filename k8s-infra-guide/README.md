# Kubernetes local cho bài thử EdgeGallery AppLCM

Hướng dẫn này **chỉ cung cấp cấu hình và lệnh để bạn tự chạy**. Không tự khởi tạo cluster. Mục tiêu là giữ MEP, AppLCM, AppRuleMgr và MEPM FE trên Docker Compose hiện có, dùng một node Minikube làm MEC host để thử deploy MEC app. `k8splugin` vẫn là container của AppLCM; chỉ app được deploy thành Kubernetes workload.

Sơ đồ hạ tầng và luồng demo: [Minikube](../diagrams/07-k8s-infra.md), [tổng thể](../diagrams/01-overall-architecture.md), [tenant deploy app](../diagrams/08-tenant-onboarding-and-deploy.md), [service và subscription](../diagrams/09-service-registration-and-consumption.md).

```text
Postman/MEPM FE → AppLCM lcmcontroller ──gRPC──→ k8splugin ──Kube API/Helm──→ Minikube
                         │                                                   └→ MEC app pod
                         └──────────────────→ MEP Compose (đang chạy)
```

## 0. Trạng thái đã kiểm tra và giới hạn quan trọng

Ngày 14/11/2026: phân vùng Linux `/` còn **27 GiB**, RAM khả dụng **~11 GiB**, CPU **12 luồng**; `minikube profile list` trả danh sách rỗng sau khi bạn `minikube delete`. Docker Engine 29.1.3, Minikube 1.38.1, kubectl 1.36.0 đã cài. Các container MEP, AppLCM, AppRuleMgr và FE vẫn healthy. Đây là số liệu chụp tại thời điểm viết; kiểm tra lại bằng `df -h /` và `free -h` trước khi chạy. Minikube yêu cầu tối thiểu 2 CPU, 2 GiB RAM và 20 GiB ổ trống [theo tài liệu chính thức](https://minikube.sigs.k8s.io/docs/start/). Dừng lại để thu hồi thêm nếu dung lượng trống giảm mạnh; với image/package thử nghiệm, nên giữ ít nhất khoảng 10 GiB dự phòng sau khi cluster đã lên.

**Ranh giới tương thích:** source `mecm-applcm-master/k8splugin/go.mod` khóa Helm **3.3.0** và `k8s.io/client-go` **0.18.4**. [Helm công bố](https://v3.helm.sh/docs/v3/topics/version_skew/) Helm 3.3 hỗ trợ Kubernetes 1.15–1.18; Minikube 1.38.1 [chỉ hỗ trợ chính thức các minor Kubernetes gần đây](https://minikube.sigs.k8s.io/docs/handbook/config/). Vì vậy cluster hiện đại có thể chạy tốt nhưng **chưa thể hứa L20 instantiate của AppLCM sẽ thành công**. Pin Kubernetes 1.35.1 dưới đây vì profile trên chính máy này đã từng lên `Ready`, và kubectl 1.36 nằm trong khoảng lệch phiên bản được Kubernetes hỗ trợ. Nếu `minikube start` từ chối phiên bản này, xem phiên bản được hỗ trợ bằng `minikube start --help` và chọn bản 1.35.x được cung cấp; không dùng `--force` để ép Kubernetes 1.18 trên Minikube mới. Muốn kiểm chứng L20 trên cluster hiện đại có thể cần nâng Helm/client-go bằng patch build riêng; việc đó nằm ngoài cấu hình hạ tầng này.

## 1. Khởi tạo cluster (bạn tự chạy)

Chạy ở terminal trên host, không chạy trong container:

```bash
cd ~/Documents/mec/edge_gallery/k8s-infra-guide
df -h /
free -h
minikube profile list
minikube start -p minikube --driver=docker --container-runtime=containerd --cpus=2 --memory=4096 --kubernetes-version=v1.35.1
minikube -p minikube status
kubectl --context=minikube get nodes -o wide
kubectl --context=minikube get pods -n kube-system
minikube -p minikube ip
df -h /
```

Kỳ vọng node `minikube` là `Ready`, các pod hệ thống dần thành `Running`. `--cpus=2` và `--memory=4096` dành cho app thử nhỏ, không phải hạn mức production. Docker driver dùng Docker hiện có, không tạo VM riêng [theo Minikube](https://minikube.sigs.k8s.io/docs/drivers/docker/). `hostIp` dùng trong AppLCM là IP từ `minikube ip` **ở lần tạo cluster này**; xóa/tạo lại cluster có thể đổi IP, khi đó phải cập nhật host record và upload kubeconfig lại.

## 2. Nối `k8splugin` với API của Minikube

Compose AppLCM hiện chỉ gắn `k8splugin` vào mạng `applcm`, còn Minikube Docker driver tạo network `minikube`. Cần override [compose.applcm-minikube.yaml](compose.applcm-minikube.yaml) để plugin tham gia cả hai mạng. **Sau khi đã tích hợp User Management BE**, mỗi lần recreate plugin cũng phải dùng override `compose.applcm-auth.yaml` và public key; chỉ dùng hai Compose file sẽ làm plugin mất `JWT_PUBLIC_KEY`, khiến L17 trả 500/31202. Lệnh dưới chỉ tác động `k8splugin`, không động tới database.

```bash
cd ~/Documents/mec/edge_gallery/k8s-infra-guide
export JWT_PUBLIC_KEY="$(cat ../user-mgmt-master/user-mgmt-local/.local/public.pem)"
docker network inspect minikube --format '{{.Name}}'
docker compose --env-file ../mecm-applcm-master/applcm-local/.env \
  -f ../mecm-applcm-master/applcm-local/compose.yaml \
  -f compose.applcm-minikube.yaml \
  -f ../user-mgmt-master/user-mgmt-local/compose.applcm-auth.yaml config --quiet
docker compose --env-file ../mecm-applcm-master/applcm-local/.env \
  -f ../mecm-applcm-master/applcm-local/compose.yaml \
  -f compose.applcm-minikube.yaml \
  -f ../user-mgmt-master/user-mgmt-local/compose.applcm-auth.yaml up -d --no-deps k8splugin
./scripts/check-readiness.sh
```

Nếu chưa tích hợp User Management BE, bỏ dòng `export` và file override auth. `check-readiness.sh` chỉ đọc trạng thái và thử TCP từ `k8splugin` tới `<minikube ip>:8443`; `OK` chưa chứng minh Helm, TLS credential hay package. Kubeconfig L17 nằm trong volume `applcm-local_k8s-artifacts` nên vẫn còn khi recreate bằng Compose hiện tại. Sau khi xóa/tạo lại cluster hoặc đổi IP/chứng chỉ, vẫn phải export kubeconfig và upload L17 mới.

## 3. Tạo kubeconfig dùng được trong container

Kubeconfig trong `~/.kube/config` thường trỏ tới certificate/key dưới `~/.minikube`, là đường dẫn **không tồn tại** trong `k8splugin`. Script dưới xuất context `minikube`, nhúng CA và client certificate/key vào một file độc lập, đặt quyền `0600` và thử đọc node. File chứa private key, được loại trừ bởi `.gitignore`.

```bash
cd ~/Documents/mec/edge_gallery/k8s-infra-guide
./scripts/export-kubeconfig.sh
kubectl --kubeconfig .local/kubeconfig get nodes
```

File `.local/kubeconfig` **không có phần mở rộng**, đúng yêu cầu upload L17. Sau khi tạo lại cluster, phải xuất lại file này; kubeconfig cũ không còn hợp lệ. Không dán nội dung file vào Postman environment hoặc tài liệu. Đọc [TESTING.md](TESTING.md) để upload qua L17.

## 4. Thử app trong K8s trước khi thử AppLCM

Manifest [manifests/mec-hello-smoke.yaml](manifests/mec-hello-smoke.yaml) dùng chính image từ `mec-apps/`. Đây là phép thử cluster, image và HTTP độc lập với logic LCM/Helm. Nếu image trên host đã bị xóa, build lại trước:

```bash
cd ~/Documents/mec/edge_gallery
docker build -t mec-hello-app:local mec-apps
minikube -p minikube image load mec-hello-app:local
kubectl --context=minikube apply -f k8s-infra-guide/manifests/mec-hello-smoke.yaml
kubectl --context=minikube -n k8s-infra-test rollout status deployment/mec-hello-smoke --timeout=120s
kubectl --context=minikube -n k8s-infra-test get pod,svc -o wide
```

Mở terminal A để forward service:

```bash
kubectl --context=minikube -n k8s-infra-test port-forward service/mec-hello-smoke 18083:8080
```

Trong terminal B (hoặc Postman):

```bash
curl -fsS http://127.0.0.1:18083/health
curl -fsS http://127.0.0.1:18083/api/hello
```

Sau khi ghi nhận kết quả, bạn có thể tự dọn **chỉ** bài thử này bằng `kubectl --context=minikube delete -f k8s-infra-guide/manifests/mec-hello-smoke.yaml`. Đừng xóa trước khi so sánh kết quả với luồng AppLCM. Test này không tự đăng ký service vào MEP và không tạo AppLCM instance.

## 5. Kiểm thử AppLCM theo từng cổng kiểm tra

Đọc [TESTING.md](TESTING.md) để chạy đúng thứ tự: health MEP/LCM → đăng ký host → upload kubeconfig → package CSAR → distribute → instantiate → xác nhận pod/Helm → MEP. Không dùng một pod triển khai thủ công làm bằng chứng L20 thành công. `mec-hello-app` đang chạy bằng Compose là một instance **khác** với pod tạo trong Minikube; không xóa container cũ hoặc service MEP đã đăng ký cho tới khi đã kiểm chứng đường mới.

## 6. Khởi động lại cluster khi Docker báo trùng địa chỉ

Nếu `minikube start` báo `failed to set up container networking: Address already in use`, **không xóa cluster ngay**. Minikube Docker driver giữ IP tĩnh trên network `minikube`; khi cluster dừng, một container khác (ví dụ `kong-service` hoặc `k8splugin`) có thể lấy IP đó.

Kiểm tra IP Minikube cần và container đang giữ IP trên host:

```bash
docker inspect minikube --format '{{(index .NetworkSettings.Networks "minikube").IPAMConfig.IPv4Address}}'
docker network inspect minikube --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{println}}{{end}}'
```

Chỉ khi **IP trùng nhau**, tách đúng container có IP trùng; thay `<container-chiem-ip>` bằng tên vừa thấy trong kết quả, không mặc định là `applcm-local-k8splugin-1`:

```bash
docker network disconnect minikube <container-chiem-ip>
minikube -p minikube start
kubectl --context=minikube get nodes -o wide
docker network inspect minikube --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{println}}{{end}}'
```

Sau khi Minikube đã lấy lại IP tĩnh, gắn lại container vừa tách bằng `docker network connect minikube <container-chiem-ip>`. Kiểm tra cả `mep-local-kong-service-1` và `applcm-local-k8splugin-1` trên network `minikube`; với container nào đang thiếu, chạy `docker network connect minikube <tên-container>`. Lệnh này chỉ thay đổi kết nối mạng, không tạo lại container hay xóa dữ liệu. Trường hợp đã xác minh ngày 20/11/2026: **Kong** giữ `192.168.49.2`, còn `k8splugin` không ở network `minikube`; tách Kong, khởi động cluster, rồi gắn lại Kong và plugin. Sau đó Minikube là `192.168.49.2`, Kong là `192.168.49.3`, và plugin có IP riêng.

```bash
cd ~/Documents/mec/edge_gallery/k8s-infra-guide
./scripts/check-readiness.sh
docker exec mep-local-kong-service-1 wget -q -O - http://minikube:30081/api/hello
```

Nếu app NodePort không còn chạy, lệnh HTTP cuối sẽ lỗi; dùng `kubectl --context=minikube -n default get pods,svc` để kiểm tra. Khi cần recreate Kong hoặc plugin với Compose, hãy khởi động Minikube **trước**, rồi dùng đầy đủ các file Compose override tương ứng để giữ network và JWT. Nếu container được recreate lúc Minikube dừng, kiểm tra IP như trên trước lần `minikube start` tiếp theo. Chỉ `minikube delete` khi thực sự muốn mất cluster/workload; nếu IP hoặc chứng chỉ đổi, export kubeconfig và chạy lại L17.

Để dừng cluster mà giữ dữ liệu, dùng `minikube -p minikube stop`. Trước lần khởi động sau, kiểm tra IP như trên nếu Kong, plugin hoặc container khác đang gắn với network `minikube`. Chỉ dùng `minikube -p minikube delete` khi thực sự muốn xóa cluster và dữ liệu Kubernetes; sau đó phải làm lại các bước 1–3.

