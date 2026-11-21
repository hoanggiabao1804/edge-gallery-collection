# AppStore FE local

Frontend AppStore Vue 2 chạy trên Nginx, kết nối **AppStore BE thật** và **User Management BE thật**. Mở `http://127.0.0.1:38198/local-login.html` để đăng nhập, sau đó vào dashboard tại `/`. Đây là trang đăng nhập nhỏ chỉ dành cho lab vì giao diện gốc trông chờ gateway SSO của EdgeGallery; nó lấy JWT qua `/v1/accesstoken` của User Management. Tài khoản phải có một trong các role `ROLE_APPSTORE_ADMIN`, `ROLE_APPSTORE_TENANT`, `ROLE_APPSTORE_GUEST`. Quyền của từng API vẫn do BE quyết định.

## Chạy

Trước tiên chạy `user-mgmt-master/user-mgmt-local` và `appstore-be-master/appstore-local`; hai Compose project này tạo các external network được dùng trong [compose.yaml](compose.yaml). Từ thư mục này:

```bash
cd ~/Documents/mec/edge_gallery/appstore-fe-master/appstore-fe-local
./compose.sh config -q
./compose.sh up -d --build
./compose.sh ps
python3 smoke.py
```

Mở `http://127.0.0.1:38198/local-login.html`. `.env.example` liệt kê image và cổng có thể đổi; Compose đọc `.env` cùng thư mục. Cổng mặc định `38198` tránh xung đột với AppLCM Rescontroller ở `38098`. Chỉ bind loopback của host. Dừng riêng FE: `./compose.sh down`; lệnh này không xóa BE, database hay external network.

Kiểm tra kết nối với `curl -i http://127.0.0.1:38198/mec-appstore/health` và `curl -i http://127.0.0.1:38198/health`: cả hai phải trả 200 `ok`. Nếu FE healthy mà hai route này trả 502, kiểm tra BE và network `appstore-local_appstore`, `user-mgmt-local_user-mgmt`. Nếu đăng nhập không được, xem quyền trong JWT và CSRF cookie; token MECM đơn thuần không đủ quyền AppStore. Kiểm tra ngày 2026-11-20 xác nhận hash mật khẩu admin trong DB khác seed; mật khẩu `.env` chỉ khớp seed cũ. Dùng mật khẩu admin đang có hiệu lực hoặc tài khoản AppStore khác; không reset DB chỉ để thử FE.

## Cách tích hợp

Trang Vue gọi `/mec-appstore/mec/appstore/v1|v2/...`; Nginx chuyển prefix `/mec-appstore/` sang `appstore-be:8099`. JWT từ User Management được lưu trong `sessionStorage` của tab và gửi bằng header `access_token` cho AppStore BE. Thao tác đăng xuất xóa token khỏi tab. AppStore FE gốc phụ thuộc `/auth/login-info` của EdgeGallery gateway với schema khác User Management BE; [patch build](patches/local-integration.patch) cấp thông tin người dùng từ claim của JWT tại runtime, không sửa source checkout. `/mec/res/v2/error-info` hiện là JSON tương thích rỗng để UI không lỗi tải từ điển mã lỗi; đây **chưa phải** response-code service thật. Các tích hợp ngoài AppStore BE như ATP, file repository và publisher vẫn phụ thuộc môi trường của BE; FE hoạt động không chứng minh luồng publish/deploy cuối cùng.

Tài liệu từng bước: [DEPLOYMENT-WALKTHROUGH.md](DEPLOYMENT-WALKTHROUGH.md). Danh sách kiểm API: [API-TEST-CHECKLIST.md](API-TEST-CHECKLIST.md), [Postman](postman/README.md). Kết quả kiểm tra: [VALIDATION.md](VALIDATION.md). Các thay đổi source ở image: [SOURCE-CHANGES.md](SOURCE-CHANGES.md).
