# Triển khai AppStore BE local từng bước

## 1. Xác định vai trò và phụ thuộc

`application.yaml` định danh microservice `mec-appstore`, HTTP 8099. Source lấy JWT public key từ User Management, đăng ký với ServiceCenter, lưu catalog/order/message trong PostgreSQL và gọi MECM North khi gói cần phân phối. Vì vậy stack local chạy app + DB riêng và nối hai mạng Docker có sẵn. AppStore là catalog/phát hành; MECM North/APM/AppLCM mới xử lý package và hạ tầng MEC.

## 2. Build Dockerfile

Stage `maven:3.8.8-eclipse-temurin-8` cài `eg-parent:1.0.0` từ POM nằm trong `dependencies/` (bản sao POM dùng cho APM local), sau đó build jar bằng JDK 8. Source gốc không bị sửa. `-DskipTests` rút ngắn build container; các bước kiểm chứng runtime bên dưới thay cho việc tuyên bố unit tests đã chạy. Runtime `eclipse-temurin:8-jre` chỉ chứa JRE, curl healthcheck và jar. User `eguser` UID 166 giữ quyền ghi vào `/usr/app` và `/home/appstore`, đúng đường dẫn upload trong config. Dockerfile chỉ sao chép `pom.xml`, `src/` và parent POM; `.env` không được đưa vào image. File `Dockerfile.dockerignore` ghi các đường dẫn cần loại khỏi context khi builder hỗ trợ ignore riêng cho Dockerfile.

## 3. Compose

`postgres` dùng PostgreSQL 12.3 như các module EdgeGallery local, volume `postgres-data`; healthcheck `pg_isready` bảo đảm DB sẵn sàng. `appstore-be` chờ DB healthy, đặt `POSTGRES_*`, `SC_ADDRESS`, `AUTH_SERVER_ADDRESS`, `MECM_NORTH_URL`. Hai external network `inventory-local_inventory` và `user-mgmt-local_user-mgmt` giải quyết DNS nội bộ. Host chỉ mở `127.0.0.1:38099`; không mở DB. Healthcheck `/health` chỉ xác nhận process HTTP, không chứng minh workflow publish.

`appstore-data` được mount tại `/usr/app` vì config có `temp-path`, `package-path`, `encrypted-key-path` và log ở dưới đó. File `appstore-be.sql` tự init bảng khi startup. Script có một số `DROP TABLE IF EXISTS` cho bảng migration cũ; volume riêng tránh tác động DB khác, nhưng vẫn nên backup dữ liệu AppStore trước khi nâng cấp source. `servicecomb.uploads.directory` là `/home/appstore` trong image (không mount riêng); nếu cần giữ file upload trong đường này qua recreate, thêm volume riêng. Quy trình package chủ yếu dùng `/usr/app/packages`.

## 4. Khởi động và kiểm tra

```bash
./compose.sh up -d --build
./compose.sh ps
python3 smoke.py
./compose.sh logs --tail=100 appstore-be
```

Sau khi chạy, `GET /health` trả 200 và một GET catalog không JWT trả 401. Bên trong Docker, `mecm-north` gọi được `http://appstore-be:8099/health`; AppStore gọi `http://mecm-north:8103/north/v1/health` và `http://user-mgmt-be:8067/oauth/token_key` được. Đây là kiểm tra mạng và auth public key, chưa phải kiểm thử ghi catalog.

## 5. Auth và workflow thử nghiệm

Lấy JWT từ User Management BE (`POST /v1/accesstoken`, xem Postman User Management), lưu `appstoreToken`, dùng **No Auth** trong Postman; script tự gắn header `access_token`. `userId` trong query phải trùng claim JWT. Cấp role AppStore tương ứng trước khi thử AS01/AS02. Test từ dễ đến khó: AS25 health → AS01 list app → AS52 list package v2 → AS02 đăng ký package (multipart `file`, `icon`, các metadata) → AS07/AS09 xem catalog → AS44 chạy ATP test → AS43 publish → các route order/MEPM. AS44/AS43 chỉ thành công khi repository/filesystem/ATP đã triển khai và cấu hình. Để triển khai MEC thực sự, tiếp tục qua MECM North/APM/AppLCM/AppO theo guide các repo đó.

`APPSTORE_SERVICE_USER/PASSWORD` trong Compose là tùy chọn cho background `OrderService`, nó tự gọi `/v1/accesstoken`. Không có credential hợp lệ, log sẽ báo `accesstoken is empty` mỗi chu kỳ; đó là lỗi luồng order background, không làm `/health` mất sẵn sàng. Không dùng mật khẩu admin cũ nếu live database đã đổi.
