# API và màn hình cần kiểm thử cho User Management FE

FE này không cung cấp business API mới. Nó gọi BE qua Nginx cùng origin. ID **FE01–FE09** là kiểm tra luồng UI/proxy; toàn bộ API của BE đã có trong [checklist User Management BE](../../user-mgmt-master/user-mgmt-local/API-TEST-CHECKLIST.md). Base URL mặc định: `{{userMgmtFeBase}}=http://127.0.0.1:38068`.

| ID | Module | Method/path | Mục đích | Điều kiện/kỳ vọng |
|---|---|---|---|---|
| FE01 | Nginx/SPA | GET `/` | Tải Vue index | 200, có `#app` |
| FE02 | Nginx | GET `/healthz` | Health FE | 200 `ok`; chưa kiểm BE |
| FE03 | Proxy → BE | GET `/health` | Health BE + CSRF cookie | 200 `ok`, `XSRF-TOKEN` |
| FE04 | Identity | GET `/v1/identity/verifycode-image` | Ảnh CAPTCHA | JPEG, `AUTHSERVERSESSIONID`; đọc mã 4 số |
| FE05 | Identity | GET `/v1/identity/verifycode-image/precheck?verifyCode=...` | Kiểm CAPTCHA trước login | `checkResult=true`; nếu sai lấy ảnh mới |
| FE06 | Spring Security | POST `/login?verifyCode=...` | Tạo session browser | Username/password BE admin, CSRF, cùng cookie jar; 200 |
| FE07 | Auth | GET `/auth/login-info` | Đọc session hiện tại | Sau login trả username; menu quản trị chỉ xuất hiện nếu đúng `admin`; anonymous có thể 404 |
| FE08 | User management | POST `/v1/users/list` | Danh sách user | Session admin + CSRF; trả `userList` |
| FE09 | Auth | GET `/auth/logout` | Kết thúc session | Chạy cuối cùng; 200 |

**Thứ tự:** FE01–FE04 → nhập mã ảnh vào `umfeVerifyCode` → FE05 (tùy chọn) → FE06 → FE07 → FE08 → FE09. FE04 tạo/đổi mã ảnh trong Redis; mỗi login cần mã mới. FE03 có post-response script lưu `XSRF-TOKEN`; FE06 và FE08 gắn `X-XSRF-TOKEN` trong pre-request. Collection [Postman](postman/user-mgmt-fe-local.postman_collection.json) chứa các script này. Không chạy FE06 nếu thiếu mã/mật khẩu thật.

Những route khác được FE gọi khi thao tác chức năng: `POST /v1/users` (register), `POST /v1/users/action/uniqueness`, `PUT /v1/users/password`, `PUT /v1/users/{id}`, `PUT /v1/users/settings/{id}`, `PUT /v1/users/status/{id}/allow|disallow`, `POST /v1/identity/mail|sms`. Để test đầy đủ các endpoint này, import collection API BE đã có và đặt `userMgmtBase=http://127.0.0.1:38068`; các request ghi cần dữ liệu/test user riêng. SMS/mail của BE local chưa cấu hình gửi thực.

`AUTHSERVERSESSIONID` xác thực màn quản trị user; `mecmToken` là JWT lấy qua U02 cho API AppLCM/AppRuleMgr. Không dùng một loại thay loại kia. Cùng host `127.0.0.1` nhưng khác port vẫn chia sẻ cookie browser/Postman; không trộn session/captcha giữa nhiều lần login song song.

**Giới hạn giao diện:** `/#/` là trang "đã đăng nhập" đối với user thường; `/#/usermgmt/center` là trang cá nhân (mọi user đã đăng nhập trừ guest); `/#/usermgmt/list` là danh sách user (FE kiểm tra đúng username `admin`, BE còn kiểm quyền admin). FE không tự mở dashboard MEPM sau login độc lập; chỉ redirect khi có tham số `return_to`.
