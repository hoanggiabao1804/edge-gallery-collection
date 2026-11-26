# MECM Inventory local

Triển khai **cả hai module trong repo**: Inventory API (`:38093`) và MECM North API (`:38103`). Cùng chạy PostgreSQL riêng, đăng ký vào ServiceCenter, xác thực JWT qua User Management BE. `mepm-proxy` cung cấp một IP:port để Inventory chuyển tiếp tác vụ đến AppLCM và AppRuleMgr; nó không mở cổng ra host.

## Yêu cầu và chạy

Cần Docker Compose, các stack `mep-local`, `user-mgmt-local`, `applcm-local`, `apprulemgr-local` đã chạy và các network `mep-local_mep`, `user-mgmt-local_user-mgmt`, `applcm-local_applcm`, `apprulemgr-local_apprulemgr` tồn tại. Service Inventory tham gia network MEP để `healthcheck-m` gọi được `http://inventory:8093`. Từ `edge_gallery/mecm-inventory-master/inventory-local`:

```bash
test -f .env || cp .env.example .env
# sửa INVENTORY_DB_PASSWORD trong .env, giữ bí mật
./compose.sh up -d --build
./compose.sh ps
python3 smoke.py
./get-mepm-ip.sh
```

Nếu `.env` đã tồn tại và stack đã chạy thì giữ nguyên mật khẩu để không mất kết nối volume DB. Không dùng `down -v` trừ khi chủ ý xóa dữ liệu. Dừng bằng `./compose.sh down`.

`get-mepm-ip.sh` trả IP nội bộ của proxy (ví dụ `172.21.0.5`). Dùng nó làm `mepmIp`, còn `mepmPort` là chuỗi `8080` khi đăng ký MEPM Inventory. IP có thể đổi sau khi recreate proxy; cập nhật bản ghi MEPM/host tương ứng nếu đổi. `hostIp` là IP Minikube từ `minikube ip`, hoàn toàn khác `mepmIp`.

## Kiểm tra kết nối

```bash
curl -i http://127.0.0.1:38093/inventory/v1/health
curl -i http://127.0.0.1:38103/north/v1/health
docker exec inventory-local-inventory-1 curl -i http://user-mgmt-be:8067/health
docker exec inventory-local-inventory-1 curl -i http://mepm-proxy:8080/lcmcontroller/v1/health
docker exec inventory-local-inventory-1 curl -i http://mepm-proxy:8080/apprulemgr/v1/health
```

Hai health API phải trả 200 `ok`; các route dữ liệu không token trả 401. Nếu hai phép thử proxy nhận 429 `Too Many Requests`, kiểm tra trực tiếp `127.0.0.1:38094`/`:38096`: đây là rate-limit từ upstream AppLCM/AppRuleMgr, không phải lỗi DNS hoặc proxy. Đợi giới hạn hết hoặc điều chỉnh rate-limit của stack nguồn khi cần kiểm thử dày.

## Token và Postman

Import [collection](postman/inventory-local.postman_collection.json) và [environment](postman/inventory-local.postman_environment.json). Lấy token hiện hành từ User Management BE U02 bằng tài khoản có role MECM; điền `mecmToken` (giá trị JWT thuần). `MECM_ADMIN` mới tạo/sửa MEPM; North đòi `APPSTORE_TENANT` hoặc `APPSTORE_ADMIN`, không phải MECM_ADMIN. Script request tự gắn header `access_token`; đặt Auth Type **No Auth**. Xem [checklist](API-TEST-CHECKLIST.md) và [hướng dẫn Postman](postman/README.md). Password admin hiện tại của User Management có thể khác `.env` ban đầu; không tự reset để giữ nguyên dữ liệu người dùng.

## Giới hạn tích hợp hiện tại

Inventory ↔ ServiceCenter/User Management/Postgres đã chạy. Proxy nối tới AppLCM/AppRuleMgr, nhưng thao tác host/sync thành công còn phụ thuộc token đúng role, bản ghi MEPM/host hợp lệ và tình trạng upstream. North có các route trỏ APM/AppO/AppStore; những repo này chưa triển khai trong lượt này, nên route package/system images chưa thể chứng minh end-to-end. Xem [VALIDATION](VALIDATION.md) để biết phần đã xác minh thực tế.
