# Validation — 2026-11-20

- `docker compose up -d --build`: Maven `BUILD SUCCESS`, không patch source. PostgreSQL và AppStore BE đều healthy.
- Host `GET http://127.0.0.1:38099/health`: HTTP 200 `ok`.
- Host `GET /mec/appstore/v1/apps` không `access_token`: HTTP 401, đúng `AccessTokenFilter`.
- MECM North container → `appstore-be:8099/health`: 200. AppStore container → `mecm-north:8103/north/v1/health`: 200. AppStore → `user-mgmt-be:8067/oauth/token_key`: 200.
- Public `GET /mec/appstore/v1/packages/pullable`: 200 `[]`; v2 với `limit=10&offset=0&appName=&sortType=DESC&sortItem=createTime`: 200 `[]`. V2 thiếu `limit` trả 400, đúng validation.
- PostgreSQL có 12 bảng `public` sau init schema. AppStore đăng ký microservice `mec-appstore` v1.0.0 với ServiceCenter theo log.
- Checklist/collection sinh từ source: 81 route, 19 controller; JSON Postman hợp lệ. Chưa có JWT AppStore role/tài khoản background hợp lệ để kiểm chứng API ghi hoặc luồng package publish/deploy. `OrderService` báo `accesstoken is empty` do `APPSTORE_SERVICE_USER/PASSWORD` chưa cấu hình. Kho file/repository, ATP và third-system chưa được triển khai trong stack này. Startup ServiceComb cũng log `produce application/octet-stream/video/mp4 is not supported`; cần test riêng download/media khi đủ dữ liệu, không xem health 200 là bằng chứng các route đó hoạt động.
