# Validation — 2026-11-20

- Image Vue production build thành công với `npm install --legacy-peer-deps` và build-time patch. Vue CLI còn cảnh báo bundle size và một import `getCookie` không dùng; build không bị chặn.
- Container `appstore-fe-local-appstore-fe-1` đang **healthy** trên `127.0.0.1:38198`. Cổng `38098` ban đầu xung đột với AppLCM Rescontroller nên đã đổi.
- `python3 smoke.py` **PASS**: `/healthz` 200, `/` 200, `/local-login.html` 200, User Management `/health` 200, AppStore BE `/mec-appstore/health` 200, public `/packages/pullable` 200, protected `/apps` 401 khi không có token, placeholder `/mec/res/v2/error-info` 200.
- Chrome headless mở `/` khi chưa có JWT và chuyển tới `/local-login.html`. GET `/health` qua FE có cookie `XSRF-TOKEN`.
- Compose config, Postman JSON/Python syntax và `patch --dry-run` trên source sạch đều hợp lệ.

**Giới hạn xác minh đăng nhập:** Thử `/v1/accesstoken` với mật khẩu admin hiện ghi trong `user-mgmt-local/.env` nhận 401 `Login failed`, log BE ghi `password incorrect`. Kiểm tra read-only hash cho thấy password trong DB **khác** seed SQL local, trong khi mật khẩu `.env` **khớp** seed. Vậy mật khẩu admin DB đã đổi sau lúc seed; không reset DB/account. Cần dùng mật khẩu admin hiện tại hoặc một tài khoản đã cấp `ROLE_APPSTORE_*` để kiểm AF05, AF08 và dashboard có dữ liệu. Publish/deploy end-to-end còn phụ thuộc các service ngoài FE/BE proxy và chưa được kiểm trong bước này.
