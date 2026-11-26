# Dừng và chạy lại EdgeGallery local

Các script này dành cho **lab đã triển khai**, chạy bằng tài khoản Linux đang dùng Docker/Minikube. Chúng đọc Compose hiện có và khôi phục các stack trong snapshot, giữ các override JWT và network Minikube. Không dùng để cài mới repo chưa build; xem [lộ trình triển khai](../README.md) cho lần đầu.

## Lệnh thường dùng

```bash
cd ~/Documents/mec/edge_gallery

# Xem container EdgeGallery và Minikube
python3 scripts/lab.py status

# Nghỉ lab hằng ngày: giữ container và network để hạn chế đổi IP
python3 scripts/lab.py stop --dry-run
python3 scripts/lab.py stop

# Chạy lại lab và profile Minikube hiện có
./scripts/lab-up.sh --dry-run
./scripts/lab-up.sh
```

Nếu muốn **down** các Compose stack (gỡ container và network Compose có thể gỡ, giữ volume và image):

```bash
./scripts/lab-down.sh --dry-run
./scripts/lab-down.sh
./scripts/lab-up.sh
```

Không cần `sudo` nếu tài khoản của bạn đã dùng được Docker. Dùng `sudo` sẽ thay HOME và có thể nhìn nhầm profile Minikube. Có thể chạy script từ thư mục bất kỳ; đường dẫn repo được tính từ vị trí script.

## Phạm vi và snapshot

Snapshot tại `scripts/.local/lab-state.json` chỉ lưu metadata: project, service, đường dẫn Compose tương đối, tên volume, image ID theo service, tên/ID container riêng, IP tham chiếu. Không lưu password, private key, access token hay bản sao `.env`. Thư mục `.local/` được gitignore. Snapshot **không phải backup database**.

Nếu chưa có snapshot, lần `up/stop/down` đầu tự đọc các container hiện có và lưu snapshot trước khi thao tác. Snapshot đã có sẽ được tái sử dụng sau `down` vì lúc đó container không còn để dò. Khi bạn thêm stack, đổi override hoặc muốn cập nhật danh sách container đang dùng, chạy **trước khi down**:

```bash
python3 scripts/lab.py snapshot --dry-run
python3 scripts/lab.py snapshot
```

Không refresh snapshot trong lúc lab mới chạy được một phần; snapshot sẽ chỉ chứa những project đang có container lúc đó. Lệnh từ chối ghi đè nếu không tìm thấy project EdgeGallery nào.

Các project được nhận diện theo nhãn Compose và đường dẫn thuộc workspace: `mep-local`, `user-mgmt-local`, `applcm-local`, `apprulemgr-local`, `inventory-local`, `apm-local`, `appo-local`, `appstore-local`, `user-mgmt-fe-local`, `mepm-fe-local`, `appstore-fe-local`, và `mec-hello-app` nếu đã tạo container. Repo có source nhưng chưa có container không được tự khởi động. Các project khác như dbt/Airflow không thuộc phạm vi.

`mep-agent-test` là container chạy riêng: script stop nhưng giữ container; up chỉ start lại nếu nó đang chạy tại thời điểm snapshot. Nếu lúc snapshot nó đã exited thì tiếp tục giữ dừng. Container riêng không có trong danh sách trên không được tự quản lý; kiểm tra `docker ps` nếu bạn bổ sung một app/agent khác.

## Thứ tự và dữ liệu được giữ

`up` chạy Minikube trước, rồi MEP → User Management → AppLCM → AppRuleMgr → Inventory → APM → AppO → AppStore BE → các FE → app Python Compose nếu có. `stop/down` làm ngược lại, dừng MEP Agent trước và dừng Minikube sau cùng.

Các Compose wrapper cũ có thể chạy `prepare.py` hoặc build lại. Script này gọi Compose trực tiếp với `--project-directory`, `.env` của từng stack và các file `-f` đọc từ nhãn container. AppLCM giữ cả override Minikube và JWT; Kong giữ override Minikube; AppRuleMgr giữ JWT. `JWT_PUBLIC_KEY` được đọc từ `user-mgmt-master/user-mgmt-local/.local/public.pem`, không in ra màn hình.

`up` dùng `--no-build --pull never --wait`, chờ từng project healthy/running rồi mới chạy tiếp. Timeout mặc định 300 giây/project, có thể tăng: `./scripts/lab-up.sh --wait-timeout 600`. Script dừng tại lỗi đầu tiên để bạn đọc lỗi; không tự rollback những stack đã chạy thành công. Sau khi xử lý nguyên nhân, có thể chạy lại `up`.

Script kiểm tra Compose, image, bind mount, secret file và sự tồn tại của các volume đã ghi nhận trước khi khởi động. Nếu chỉ mất tag nhưng image ID của container cũ còn tồn tại, script khôi phục tag từ đúng image đó trong bước `up`. Nếu image đã bị xóa thật thì cần build/pull lại bằng hướng dẫn repo tương ứng. Volume bị xóa thì cần khôi phục dữ liệu; script không âm thầm tạo DB trắng. Không chạy `down -v`, prune, `--rmi`, `--remove-orphans`, reset credential hay `minikube delete`.

`down` không phải cách dọn image/cache. Dữ liệu trong **writable layer của container Compose** sẽ mất khi container bị gỡ; database/package của các stack dùng named volume và được giữ. File host `.env`, secret, kubeconfig cũng được giữ. Container `mep-agent-test` còn tham chiếu network MEP có thể khiến Compose thông báo `Resource is still in use`; network đó được giữ và tái sử dụng.

## Minikube và IP sau restart

Nếu profile `minikube` đã tồn tại lúc snapshot, mặc định `stop/down` gọi `minikube -p minikube stop`; `up` gọi `minikube -p minikube start` với profile cũ. Script không tạo profile thay thế nếu profile cũ bị xóa. Workload, Helm release và dữ liệu cluster được giữ theo cơ chế stop/start của Minikube.

Để tránh lỗi IP bị chiếm sau reboot, script ngắt kết nối network `minikube` của các container lab đã ghi nhận (thường Kong/K8s plugin) sau khi dừng. Khi chạy lại, Minikube khởi động trước; các container còn tồn tại được nối lại cùng DNS alias rồi Compose mới bật service. Container ngoài lab không bị ngắt mạng. Nếu vẫn gặp `Address already in use`, xem [hướng dẫn Minikube](../k8s-infra-guide/README.md); script không xóa cluster hoặc can thiệp container lạ.

Nếu bạn muốn tự quản lý Minikube:

```bash
./scripts/lab-down.sh --skip-minikube
./scripts/lab-up.sh --skip-minikube
```

Khi dùng tùy chọn này, script không start/stop/disconnect network Minikube; bạn phải bảo đảm cluster và network cần cho Compose đã sẵn sàng. MEC app trong K8s tiếp tục chạy nếu bạn không dừng cluster.

`stop/up` thường giữ IP ổn định hơn `down/up`, nhưng không bảo đảm IP cố định. Cuối `up`, script in IP Minikube và MEPM proxy để so với snapshot. Nếu proxy đổi IP, kiểm tra `mepmIp` trong Postman **và bản ghi Inventory**; thay environment Postman không tự sửa database. Nếu Minikube đổi IP hoặc kubeconfig không còn truy cập được, thực hiện export kubeconfig và upload lại theo [K8s guide](../k8s-infra-guide/README.md). Script không gọi API sửa bản ghi hay tự redeploy CSAR.

## Kiểm tra sau khi chạy lại

```bash
python3 scripts/lab.py status
minikube -p minikube status
kubectl --context=minikube get nodes -o wide
kubectl --context=minikube get pods,svc -A
curl -fsS http://127.0.0.1:33759/health-check/v1/edge/health
curl -fsS http://127.0.0.1:38093/inventory/v1/health
./mecm-inventory-master/inventory-local/get-mepm-ip.sh
```

Lấy token mới khi token cũ hết hạn. Kiểm tra I21/I24, L10/L22 và đường gateway tới app theo trạng thái demo của bạn. Container healthy chỉ xác nhận probe của service, chưa chứng minh mọi API/kết nối nghiệp vụ hoạt động. NTP cần kết nối upstream thật; nếu chỉ NTP unhealthy thì kiểm tra UDP/123 theo README MEP.

## Kiểm tra script

```bash
python3 scripts/test_lab.py
./scripts/lab-down.sh --dry-run
./scripts/lab-up.sh --dry-run
```

Unit test chạy offline, không gọi Docker/Minikube thật. Dry-run đọc trạng thái Docker và cấu hình để kiểm tra rồi in lệnh; không stop/start/remove container, không ghi snapshot. Việc tạo bộ script được kiểm tra bằng unit test và dry-run; không tự thực hiện vòng down/up thật trên lab của bạn.
