# Triển khai AppStore FE local: từng bước và lý do

## 1. Đọc luồng trong source

`package.json` cho thấy đây là Vue 2/Vue CLI 3. `src/tools/api.js` gọi AppStore BE qua `/mec-appstore/mec/appstore/v1/` và `/v2/`. `Nav.vue` lấy `accessToken`, `userId`, `authorities` từ `/auth/login-info` của gateway EdgeGallery và mở WebSocket session. User Management BE local có `/v1/accesstoken` trả JWT nhưng `/auth/login-info` không cùng schema. Vì thế cần cầu nối đăng nhập trong bản build local. AppStore BE xác thực bằng header `access_token`.

## 2. Dockerfile: build trong image, runtime Nginx

[Dockerfile](Dockerfile) dùng `node:14-bullseye` cho dependency cũ. Upstream `package-lock.json` không khớp `eg-view` của `package.json`, nên `npm ci` lỗi; `npm install --legacy-peer-deps --no-audit --no-fund` đã build thành công, chỉ thay dependency **trong image**. `COPY . .` chứa source gốc rồi `patch -p1` áp [patch](patches/local-integration.patch) trước `vue-cli-service build`. Không chạy lint `--fix` trên checkout. Stage cuối `nginx:1.27-alpine` chỉ chứa `dist/`, HTML đăng nhập và cấu hình proxy. [Dockerfile.dockerignore](Dockerfile.dockerignore) loại `.env`, `node_modules`, `dist`, Postman/doc khỏi context.

[create_patch.py](create_patch.py) tái tạo patch từ source sạch khi cần review hoặc nâng version; chạy nó chỉ khi chủ ý cập nhật patch. Build luôn dùng patch đã lưu, không chạy script trên source. Nội dung từng hunk ghi ở [SOURCE-CHANGES.md](SOURCE-CHANGES.md).

## 3. Một origin cho browser, AppStore BE và User Management

[nginx.conf](nginx.conf) nghe 8080 trong container. `/` trả SPA, fallback về `index.html`; `/healthz` là health của chính FE. `/health` và `/v1/accesstoken` proxy đến `user-mgmt-be:8067`, giữ cookie CSRF trên cùng host browser. `/mec-appstore/` proxy đến `appstore-be:8099/`, bỏ đúng prefix ngoài; `access_token` được chuyển tiếp. `/mec/res/v2/error-info` là JSON rỗng có đúng hai locale cho UI lab, vì response-code gateway chưa triển khai. Nó không cung cấp mô tả lỗi thực.

[local-login.html](local-login.html) GET `/health` để nhận `XSRF-TOKEN`, rồi POST username/password đến User Management với `X-XSRF-TOKEN`. Trang chỉ chấp nhận JWT có role `APPSTORE_*`, lưu token trong `sessionStorage` và chuyển về `/`. Nó không lưu mật khẩu; tab đóng sẽ mất token. Patch trong `src/main.js` gắn token vào axios `access_token`; `api.js` giải claim JWT cho Nav, kiểm hạn token và xóa token khi logout; `Nav.vue` không mở WebSocket khi không có session ID. Điều này thay thế hợp đồng gateway SSO cũ chỉ trong bản build local.

## 4. Compose và network

[compose.yaml](compose.yaml) nối container FE vào hai external network: `appstore-local_appstore` để gọi DNS `appstore-be`, `user-mgmt-local_user-mgmt` để gọi `user-mgmt-be`. Hai BE cần khởi động trước. Port `127.0.0.1:38198:8080` chỉ cho phép truy cập từ host và tránh `38098` của Rescontroller. `restart: unless-stopped` hỗ trợ reboot; healthcheck gọi `/healthz`, còn [smoke.py](smoke.py) kiểm tra BE proxy riêng. `no-new-privileges` giới hạn đặc quyền. `compose.sh` luôn dùng đúng compose file dù gọi từ thư mục khác.

## 5. Kiểm thử

1. `./compose.sh config -q`, `./compose.sh up -d --build`, `./compose.sh ps`: chờ trạng thái healthy.
2. `python3 smoke.py`: kiểm HTML SPA, trang login, User Management, AppStore BE, API public, API bảo vệ và route tương thích mã lỗi. API bảo vệ trả 401 khi chưa có token là đúng.
3. Đăng nhập browser bằng tài khoản User Management có `ROLE_APPSTORE_*`, quan sát dashboard và Network: request `/mec-appstore/...` phải có `access_token`; quyền từng menu phụ thuộc role.
4. Import [Postman collection](postman/appstore-fe-local.postman_collection.json), chạy AF01–AF08 theo [hướng dẫn](postman/README.md). Collection AppStore BE riêng cung cấp toàn bộ API nghiệp vụ.

Nếu FE sống nhưng proxy lỗi, xem `./compose.sh logs --tail=100`. Nếu login thành công mà API AppStore 403, xem `authorities` của JWT và quyền route BE. Nếu page hiển thị nhưng chức năng publish/deploy lỗi, kiểm các dependency BE như ATP, file repository, MECM; đừng suy ra do FE proxy.
