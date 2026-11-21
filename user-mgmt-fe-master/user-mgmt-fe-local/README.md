# User Management FE local

Giao diện Vue 2 của `user-mgmt-fe-master` chạy trong Nginx tại **http://127.0.0.1:38068/**. Nginx chuyển `/login`, `/auth/*`, `/v1/*` và `/oauth/*` tới **User Management BE thật** qua Docker network `user-mgmt-local_user-mgmt`. Source FE gốc không bị sửa; không cần patch build.

## Chạy nhanh

Điều kiện: Docker Engine/Compose v2, User Management BE đã chạy và healthy (`curl -fsS http://127.0.0.1:38067/health`). Build đầu cần tải Node/Nginx và npm dependencies; không tạo thêm DB hay secret cho FE.

```bash
cd ~/Documents/mec/edge_gallery/user-mgmt-fe-master/user-mgmt-fe-local
./compose.sh up -d --build
./compose.sh ps
python3 smoke.py
```

Mở **http://127.0.0.1:38068/**. Tài khoản quản trị giao diện là `admin`; mật khẩu là giá trị `USER_MGMT_ADMIN_PASSWORD` trong `user-mgmt-master/user-mgmt-local/.env` (không phải mật khẩu/key của MEPM FE). Đọc file trên máy của bạn, không đưa mật khẩu vào collection export hoặc commit. Nhập CAPTCHA ảnh trên giao diện để đăng nhập. Sau login, vào **User Management → User List** để xác nhận danh sách user từ BE. Các thao tác đổi role/khóa/xóa user là thay đổi dữ liệu thật.

### Sau khi đăng nhập thấy màn "đã đăng nhập"

Đây là hành vi của FE gốc, không phải trang bị treo. Menu **User Management** và route `/#/usermgmt/list` chỉ được FE bật khi `username` đúng bằng **`admin`**. Tài khoản khác như `testUser2` ở URL gốc `/#/` chỉ thấy trạng thái đã đăng nhập và nút đăng xuất, ngay cả khi có quyền API MECM; FE kiểm tra tên đăng nhập, không đọc role để bật menu. Với tài khoản thường, có thể mở `http://127.0.0.1:38068/#/usermgmt/center` để xem/chỉnh thông tin cá nhân. Muốn xem danh sách user, đăng xuất và đăng nhập tài khoản `admin`, rồi mở `http://127.0.0.1:38068/#/usermgmt/list`.

FE này thường đóng vai trò trang đăng nhập cho ứng dụng khác: khi URL có `return_to`, sau khi login nó chuyển về URL đó. Chạy độc lập tại `/` mà không có `return_to` sẽ không tự chuyển sang dashboard MEPM. Backend có thể cấp `mecmToken` qua API riêng; session đăng nhập FE không tự đưa token vào MEPM FE.

Muốn đổi cổng, tạo `.env` từ `.env.example` và sửa `USER_MGMT_FE_PORT`; chạy lại `./compose.sh up -d`. Nếu đổi cổng, truyền `--base http://127.0.0.1:<cổng>` cho `smoke.py`. Dừng riêng FE bằng `./compose.sh down`; không tác động PostgreSQL/Redis của BE.

## Postman và mức độ xác minh

`postman/user-mgmt-fe-local.postman_collection.json` gồm **FE01–FE09** cho trang tĩnh, proxy, CAPTCHA, session login và danh sách user. Import environment kèm theo, nhập mật khẩu admin vào Current value của `umfeAdminPassword`. Chạy FE01–FE04, đọc mã từ FE04 rồi nhập `umfeVerifyCode`; FE05 là precheck, FE06 login, FE07/FE08 kiểm session và danh sách; FE09 logout cuối cùng. Giữ cookie jar cùng host `127.0.0.1`. Chi tiết ở [postman/README.md](postman/README.md) và [API-TEST-CHECKLIST.md](API-TEST-CHECKLIST.md).

Bộ [User Management BE API đầy đủ](../../user-mgmt-master/user-mgmt-local/postman/README.md) đã có UM01–UM17/O01–O05. Có thể chạy chính collection BE đó **qua FE proxy** bằng cách đặt `userMgmtBase=http://127.0.0.1:38068`; không cần sao chép toàn bộ endpoint sang một collection FE. `mecmToken` từ U02 dùng cho AppLCM/AppRuleMgr; giao diện quản lý user dùng **session `AUTHSERVERSESSIONID` và CSRF**, hai luồng xác thực khác nhau.

`smoke.py` chỉ xác minh kết nối và cookie bằng request đọc; để chứng minh admin login/user list end-to-end, chạy FE04–FE08 trong Postman hoặc thử trực tiếp trên trình duyệt. Xem [VALIDATION.md](VALIDATION.md) để biết bước nào đã được chạy thật.

## Tài liệu triển khai

[DEPLOYMENT-WALKTHROUGH.md](DEPLOYMENT-WALKTHROUGH.md) giải thích Dockerfile, Nginx, Compose, luồng cookie và cách kiểm tra từng lớp. [SOURCE-CHANGES.md](SOURCE-CHANGES.md) ghi rõ không có patch/sửa source. Sơ đồ nằm ở [diagrams/10-user-mgmt-fe-local.md](../../diagrams/10-user-mgmt-fe-local.md).

FE này phục vụ đăng nhập và quản lý user của User Management BE. Nó **không tự thay thế** màn login `name/key` hiện tại của `mecm-mepm-fe-master`; tích hợp SSO giữa hai FE là việc riêng cần kiểm tra luồng OAuth redirect/callback. FE cũng không tạo `mecmToken` vào Postman tự động: dùng U02 của BE nếu muốn test API MECM.
