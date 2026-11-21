# Validation (2026-11-20)

- `docker compose up -d --build`: Maven `BUILD SUCCESS`, không patch source. PostgreSQL healthy; AppO health HTTP 200 `ok`.
- MECM North → `mecm-appo:8091` trả 200; AppO → APM `mecm-apm:8092` và Inventory `inventory:8093` đều 200.
- GET AppO DB-list không `access_token` trả 401 đúng filter. ServiceComb đăng ký với ServiceCenter theo log.
- PostgreSQL có 52 bảng sau khởi động, gồm AppO migration và bảng Camunda.
- Proxy MEPM đã thêm `/rescontroller/` và Docker DNS động. Từ AppO, cả `/rescontroller/v1/health`, `/lcmcontroller/v1/health`, `/apprulemgr/v1/health` qua proxy đều trả 200. IP proxy giữ `172.21.0.5` sau recreate. Chưa xác nhận một tác vụ VIM thực tế.
- Chưa chạy request có JWT/tạo instance thực tế: tài khoản User Management hiện hành không khớp password admin lưu cũ. Không reset tài khoản/dữ liệu. AppLCM/AppRuleMgr/ResController trước đó trả 429 vì thời điểm reset rate-limit trong bộ nhớ nằm khoảng 5 giờ sau đồng hồ hiện tại; restart ba API đã xóa trạng thái đó và health hiện trả 200. Cần kiểm tra lại sau lần đổi giờ tiếp theo. Minikube không thay thế backend VM/OpenStack cho toàn bộ Resource Manager.

Lặp lại kiểm tra read-only bằng `python3 smoke.py`; có token đúng role, dùng `python3 smoke.py --tenant-id <UUID> --token-file /path/to/token.txt`.
