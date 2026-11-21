# AppStore BE local

Stack này chạy AppStore BE từ source sạch cùng PostgreSQL riêng. AppStore là nơi nhận/duyệt/phát hành gói ứng dụng; việc phân phối và cài lên MEC host do MECM North → APM/AppLCM/AppO xử lý. AppStore BE **không thay thế** các service triển khai MEC đã có.

## Chạy

Cần các stack `user-mgmt-local` (JWT + ServiceCenter) và `inventory-local` (MECM North) đang chạy, vì Compose dùng hai external network của chúng. Từ thư mục này:

```bash
cd ~/Documents/mec/edge_gallery/appstore-be-master/appstore-local
./compose.sh up -d --build
./compose.sh ps
python3 smoke.py
```

Nếu thư mục checkout khác, thay đường dẫn `cd` tương ứng. Compose đọc `.env` local có mật khẩu PostgreSQL ngẫu nhiên; `.env.example` liệt kê tùy chọn. Không commit `.env`. API chỉ bind `127.0.0.1:38099`, thử `curl http://127.0.0.1:38099/health` (200 `ok`). Log: `./compose.sh logs --tail=100 appstore-be`. Dừng: `./compose.sh down`; lệnh này giữ hai volume. **Không dùng `down -v` nếu cần giữ DB/gói.**

## Kết nối hiện có

- `appstore-be:8099` trên `inventory-local_inventory`, đúng `APPSTORE_SERVER_ADDRESS` của MECM North. AppStore gọi `mecm-north:8103` qua cùng network.
- `user-mgmt-be:8067` cung cấp `/oauth/token_key`, `service-center:30100` để đăng ký ServiceComb trên `user-mgmt-local_user-mgmt`.
- PostgreSQL riêng, schema tự chạy từ `src/main/resources/appstore-be.sql`; file/temp/package trong volume `appstore-data` gắn `/usr/app`.
- Luồng publish/test/ảnh còn dùng `FILESYSTEM_ADDRESS`, repository, ATP; các biến đang để trống hoặc trỏ tên DNS chưa triển khai. Đường mạng đến MECM đã kiểm tra, nhưng **chưa khẳng định** publish/deploy end-to-end.

AppStore request cần `access_token` JWT thuần từ User Management với role `APPSTORE_TENANT`, `APPSTORE_ADMIN` hoặc `APPSTORE_GUEST` tùy route. Một số route developer cần `DEVELOPER_ADMIN/TENANT`. UserMgmt tạo token nhưng quyền phải cấp cho tài khoản thật; token chỉ có `MECM_*` sẽ bị 403 ở AppStore. Nếu dùng tác vụ nền `OrderService`, đặt `APPSTORE_SERVICE_USER` và `APPSTORE_SERVICE_PASSWORD` bằng tài khoản hiện có trong User Management. Không có cặp này, lịch đồng bộ order ghi lỗi xác thực; API/health vẫn chạy. Không tạo tài khoản mặc định giả.

Postman: [postman/README.md](postman/README.md), danh sách đầy đủ [API-TEST-CHECKLIST.md](API-TEST-CHECKLIST.md). Mọi thao tác ghi/xóa cần dữ liệu thật và body đúng DTO; collection chứa đủ 81 route, query params và form-data field từ source, body JSON `{}` là chỗ điền cho DTO cụ thể.

Giải thích cấu hình chi tiết: [DEPLOYMENT-WALKTHROUGH.md](DEPLOYMENT-WALKTHROUGH.md). Kiểm chứng thực tế: [VALIDATION.md](VALIDATION.md). Source changes: [SOURCE-CHANGES.md](SOURCE-CHANGES.md).
