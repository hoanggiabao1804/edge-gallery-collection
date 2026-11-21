# MECM APM local

APM (Application Package Manager) quản lý onboarding, lưu thông tin, đồng bộ và phân phối package ứng dụng đến MEPM/AppLCM. Stack local gồm APM `:38092` và PostgreSQL, dùng ServiceCenter và User Management BE đang chạy. APM nối trực tiếp Inventory qua network Docker; MECM North cũng gọi được APM theo `http://mecm-apm:8092`.

## Chạy

Cần Docker Compose và hai stack `user-mgmt-local`, `inventory-local` đang chạy. Từ thư mục `edge_gallery/mecm-apm-master/apm-local`:

```bash
test -f .env || cp .env.example .env
# sửa APM_DB_PASSWORD nếu đây là lần đầu; không đổi khi đã có volume DB
./compose.sh up -d --build
./compose.sh ps
python3 smoke.py
```

APM publish `127.0.0.1:38092`, PostgreSQL không publish ra host. Dữ liệu DB ở volume `apm-local_postgres-data`; CSAR APM lưu ở volume `apm-local_packages` gắn vào `/usr/app/packages`. `./compose.sh down` dừng stack và giữ dữ liệu; `down -v` xóa dữ liệu.

## Kết nối kiểm tra được

```bash
curl -i http://127.0.0.1:38092/apm/v1/health
docker exec inventory-local-mecm-north-1 curl -i http://mecm-apm:8092/apm/v1/health
docker exec apm-local-mecm-apm-1 curl -i http://inventory:8093/inventory/v1/health
```

Cả ba cần trả 200. APM dùng `service-center:30100` để đăng ký và `user-mgmt-be:8067/oauth/token_key` để xác minh JWT. API bảo vệ cần header `access_token` chứa token MECM, không phải Bearer. Password User Management `.env` cũ có thể khác password hiện hành; lấy token từ đăng nhập User Management U02. Có token, thử read-only: `python3 smoke.py --tenant-id <tenant-uuid> --token-file /path/to/token.txt`.

## Postman và onboarding

Import [collection](postman/apm-local.postman_collection.json) và [environment](postman/apm-local.postman_environment.json), xem [hướng dẫn Postman](postman/README.md) và [checklist đủ 18 route](API-TEST-CHECKLIST.md). Upload package là **AP01** `POST /apm/v1/tenants/{tenantId}/packages/upload`, form-data `file`, `appPackageName`, `appPackageVersion`, `hostList`. `hostList` là `192.168.49.2` hoặc `192.168.49.2,192.168.49.3`, không phải JSON array. Có thể build gói hello bằng `python3 ../../mec-apps/csar/build.py` từ thư mục này rồi chọn `../../mec-apps/dist/mec-hello-app.csar` trong Postman.

Đường APM upload/async distribution cần MECM token hợp lệ, Inventory có MEPM/host record, AppLCM hoạt động và package đúng định dạng. `PUSH_IMAGE=false` tránh phụ thuộc Docker registry ngoài lab; điều này **không** nạp image vào Minikube. Image `mec-hello-app:local` vẫn phải được load như hướng dẫn [mec-apps/csar](../../mec-apps/csar/README.md). APM là một luồng quản lý package khác với API L19 trực tiếp của AppLCM; không dùng packageId của hai luồng thay thế nhau mà không kiểm tra bản ghi.

Xem [giải thích triển khai](DEPLOYMENT-WALKTHROUGH.md), [kiểm chứng](VALIDATION.md) và [thay đổi source](SOURCE-CHANGES.md).
