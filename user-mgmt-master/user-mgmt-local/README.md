# User Management BE local cho MECM

Mục tiêu: chạy **User Management BE** từ `user-mgmt-master` trên Docker và lấy JWT thật bằng `POST /v1/accesstoken`, sau đó dùng header `access_token` với AppLCM/AppRuleMgr. Không cần `user-mgmt-fe` cho luồng Postman này. Checkout upstream không bị sửa; mọi patch Go được áp dụng trong Docker build.

Sơ đồ triển khai và luồng liên repo: [User Management BE](../../diagrams/05-user-mgmt-local.md), [tổng thể](../../diagrams/01-overall-architecture.md), [quy trình tenant deploy app](../../diagrams/08-tenant-onboarding-and-deploy.md).

## Điều kiện

- Docker Engine + Compose v2, OpenSSL, Python 3.
- Các Compose MEP, AppLCM và AppRuleMgr đã chạy; network `applcm-local_applcm` và `apprulemgr-local_apprulemgr` tồn tại. Minikube không cần cho riêng chức năng cấp token.
- Dung lượng trống cho Maven/Java image và cache: nên còn nhiều GB; lần build đầu có thể mất thời gian vì tải dependency.

## Chạy

```bash
cd ~/Documents/mec/edge_gallery/user-mgmt-master/user-mgmt-local
python3 prepare.py
./compose.sh up -d --build
docker compose ps
python3 smoke.py --skip-mecm
```

`prepare.py` tạo `.env` (DB password, mật khẩu admin local, OAuth client secret, passphrase), khóa RSA cố định và bản seed SQL local chứa hash mật khẩu admin mới. Các file này nằm trong `.env`/`.local/`, bị `.gitignore` loại trừ. Script không in secret. `user-mgmt-be` chỉ bind `127.0.0.1:38067`; Service Center bind `127.0.0.1:38100` để debug. PostgreSQL/Redis không mở cổng host.

Sau khi backend pass smoke, nối khóa công khai và các patch JWT vào MECM:

```bash
./connect-mecm.sh
python3 smoke.py
```

`connect-mecm.sh` rebuild **lcmcontroller, k8splugin, apprulemgr**, giữ nguyên PostgreSQL/volume và các service khác. Patch Auth được copy vào image build; không sửa `lcmcontroller/`, `k8splugin/`, hoặc `mecm-apprulemgr-master/util/`. Nếu network `minikube` tồn tại, script tự áp thêm override của `k8s-infra-guide` để k8splugin vẫn tham gia network đó.

Để test Postman, import environment và smoke collection trong `postman/`. Có thêm `postman/user-mgmt-api.postman_collection.json` cho toàn bộ 17 route controller và 5 route Spring Security/OAuth2; xem checklist để biết route đã smoke và route chưa test runtime. Mật khẩu admin local đọc từ `.env`, nhập **Current value** cho `userMgmtAdminPassword`; chạy U01 → U06. U02 lưu `mecmToken` và `tenantId`. U03/U04 kiểm AppLCM, U05/U06 kiểm AppRuleMgr. Xem [API-TEST-CHECKLIST.md](API-TEST-CHECKLIST.md).

## Lệnh kiểm tra nhanh

```bash
curl -i http://127.0.0.1:38067/health
docker compose logs --tail=80 user-mgmt-be
docker compose ps
```

Nếu đổi mật khẩu admin trong `.env` sau khi DB đã tạo, seed cũ trong PostgreSQL không tự đổi; dùng đúng file `.env` cũ hoặc đổi mật khẩu qua API. **Không** dùng `docker compose down -v` nếu muốn giữ user/DB. Thay cặp khóa RSA sẽ làm tất cả token cũ hết hiệu lực; chạy lại `connect-mecm.sh` và U02.

## Giới hạn có chủ ý

Luồng này chứng minh token thật do User Management ký được AppLCM xác minh, nhưng chưa tích hợp SSO vào dashboard MEPM FE và chưa thay thế cơ chế `name`/`key` legacy của AppLCM. `GET /v1/health` và các route proxy MEP trong AppLCM không yêu cầu JWT; đừng dùng chúng làm bằng chứng kiểm tra quyền. Endpoint cần chọn là L10 hoặc route quản lý có `ValidateAccessToken`. Chạy `smoke.py` để kiểm cả token hợp lệ và token sai.
