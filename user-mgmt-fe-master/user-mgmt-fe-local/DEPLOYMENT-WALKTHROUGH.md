# Triển khai User Management FE local: từng bước và lý do

## 1. Đọc source để xác định luồng thật

`src/tools/api.js` gọi `/login`, `/auth/login-info`, `/auth/logout`, `/v1/identity/*` và `/v1/users/*`; các component `Login.vue`, `Verify.vue`, `UserList.vue` sử dụng API thật, không import `api2.js` mock. `Login.vue` gửi username/password với CAPTCHA và header `X-XSRF-TOKEN`; BE lưu trạng thái đăng nhập trong cookie `AUTHSERVERSESSIONID`. `UserList.vue` chỉ cho user `admin` vào trang danh sách. Vì thế trang tĩnh đơn độc không đủ: phải đưa FE và BE dưới cùng origin để browser gửi cookie/session/CSRF.

## 2. Dockerfile: build Vue, chạy Nginx

[Dockerfile](Dockerfile) dùng `node:14-bullseye` ở stage build vì repo là Vue CLI 4/Vue 2 cũ. Nó copy `package.json` rồi `npm install --legacy-peer-deps`; tách bước này giúp Docker cache dependency khi chỉ sửa source. `COPY . .` đưa source vào **image build**, không sửa checkout. Chạy `vue-cli-service build` trực tiếp vì script upstream `npm run build` chạy `lint --fix` trước khi build; việc tự sửa file trong image không có lợi cho demo. Kết quả `dist/` được copy sang `nginx:1.27-alpine`; container runtime không cần Node/npm. [Dockerfile.dockerignore](Dockerfile.dockerignore) bỏ `node_modules`, `dist`, Postman/doc và `.env` khỏi build context.

Nếu dependency upstream cũ gây lỗi build, chỉ thêm patch dưới `user-mgmt-fe-local/patches/` rồi áp dụng trong Dockerfile. Hiện tại **không có patch**.

## 3. Nginx: một origin cho SPA và API

[nginx.conf](nginx.conf) nghe cổng nội bộ `8080`. `/healthz` là health của Nginx; `/` và file tĩnh được phục vụ từ `dist/`, route SPA fallback về `index.html`. Các location chính xác `/health`, `/login`, `/logout` và prefix `/auth/`, `/v1/`, `/oauth/` proxy nguyên method/path/query/body đến `user-mgmt-be:8067`. `proxy.conf` chuyển Host, IP client và protocol; không rewrite cookie. Proxy này cho browser gọi `127.0.0.1:38068` cả lúc tải Vue lẫn lúc GET ảnh CAPTCHA/POST login, tránh CORS và giúp session/CSRF cookie cùng host.

Thứ tự location có chủ ý: nếu không đặt `/v1/` và `/auth/` trước fallback SPA, lỗi BE có thể bị thay bằng HTML `index.html` HTTP 200, gây hiểu sai kết quả API. `/healthz` chỉ chứng minh Nginx sống; `/health` phải nhận `ok` từ BE mới chứng minh proxy.

## 4. Compose: nối BE đang chạy

[compose.yaml](compose.yaml) chỉ khai báo một service `user-mgmt-fe`; cổng host `127.0.0.1:38068` tránh mở ra LAN. Nó dùng external network `user-mgmt-local_user-mgmt` do Compose của BE đã tạo, nên DNS nội bộ `user-mgmt-be` phân giải được. Không thêm BE/PostgreSQL/Redis vào file FE vì các container này đã do `user-mgmt-local` quản lý. Healthcheck gọi `/healthz`; restart policy giúp FE khởi động lại sau reboot. `security_opt: no-new-privileges` hạn chế nâng quyền trong container.

`compose.sh` là wrapper dùng đường dẫn tuyệt đối đến file Compose của chính thư mục, tránh chạy nhầm project. `.env.example` ghi cổng/image có thể đổi; không có secret trong FE. Lệnh khởi động: `./compose.sh up -d --build`. `./compose.sh down` chỉ xóa container/network do project FE sở hữu, **không** xóa network external và volume BE.

## 5. Kiểm thử theo lớp

1. `./compose.sh config -q` kiểm Compose; `./compose.sh ps` phải thấy `healthy`.
2. `python3 smoke.py` kiểm `/healthz`, trang Vue, `/health` BE, cookie CSRF, ảnh CAPTCHA JPEG + session cookie và `/auth/login-info` (anonymous thường 404).
3. Trên browser hoặc Postman, lấy ảnh CAPTCHA rồi login `admin` với mật khẩu BE local. Cookie session phải được giữ; `GET /auth/login-info` trả `username=admin`.
4. `POST /v1/users/list` trả `userList`; đây là kiểm tra UI gọi BE với quyền admin thật. Sau đó logout.

Mật khẩu admin lấy từ `user-mgmt-master/user-mgmt-local/.env`; không dùng mật khẩu trống của MEPM FE. Chạy U02 qua BE tạo JWT MECM cho AppLCM/AppRuleMgr nhưng **không tạo browser session**. Nếu FE01/FE02 pass mà FE03 lỗi 502, kiểm BE healthy và external network; nếu FE03 pass nhưng login 403, kiểm cookie `XSRF-TOKEN`, header `X-XSRF-TOKEN`, ảnh CAPTCHA và session cùng host.
