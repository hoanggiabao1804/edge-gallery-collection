# Kiểm chứng User Management FE local

Ngày **20/11/2026**, chạy trên host tại `~/Documents/mec/edge_gallery/`:

| Kiểm tra | Kết quả quan sát |
|---|---|
| `docker compose config -q` | Pass, network external `user-mgmt-local_user-mgmt` hợp lệ |
| Build Docker | Pass từ source FE sạch, không patch; Vue CLI tạo `dist/` |
| Container FE | `user-mgmt-fe-local-user-mgmt-fe-1` chạy và `healthy`; bind `127.0.0.1:38068:8080` |
| `smoke.py` FE01–FE02 | `/healthz`, Vue `index.html` và JS bundle đều 200 |
| `smoke.py` FE03 | `/health` qua proxy trả 200 `ok`, cookie `XSRF-TOKEN` |
| `smoke.py` FE04 | CAPTCHA qua proxy trả 200 `image/jpeg`, cookie `AUTHSERVERSESSIONID` |
| `smoke.py` FE05 | `/auth/login-info` trả HTTP 404 cho session chưa đăng nhập; đây là phản hồi anonymous từ BE |

Lệnh lặp lại:

```bash
cd ~/Documents/mec/edge_gallery/user-mgmt-fe-master/user-mgmt-fe-local
./compose.sh config -q
./compose.sh ps
python3 smoke.py
```

Đã xác nhận thêm luồng phiên quản trị qua cổng FE `38068`, dùng tài khoản `admin` từ cấu hình BE và CAPTCHA ảnh mới:

| ID | Kết quả |
|---|---|
| FE06 | `POST /login` với cookie session và `X-XSRF-TOKEN` → 200, body rỗng |
| FE07 | `GET /auth/login-info` → 200, `username=admin` và quyền MECM/ADMIN |
| FE08 | `POST /v1/users/list` với session + CSRF → 200, có `totalCount` và `userList` |
| FE09 | `GET /auth/logout` → 200 `Succeed` |

Lưu ý phép thử `curl`/Python phải giữ **cùng cookie jar** từ FE04 đến FE09. Một phép thử ban đầu đọc file cookie của `curl` bằng Python khiến cookie phiên bị xem là hết hạn; khi giữ cookie đúng, login và API quản trị đều thành công. Mã CAPTCHA và mật khẩu không ghi vào tài liệu hay log kiểm chứng.

Build hiển thị cảnh báo Webpack về vendor bundle ~1.34 MiB, **không phải lỗi build**. Chưa kiểm tra trực quan bằng trình duyệt hoặc SSO với MEPM FE. Source `src/`, `public/`, `package.json`, `vue.config.js` không bị sửa.
