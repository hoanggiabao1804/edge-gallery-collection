# API test checklist qua MEPM FE

Base `{{feBase}}` mặc định `http://127.0.0.1:38200`. Đây là cùng API AppLCM/AppRule Mgr hiện có nhưng đi qua proxy Nginx FE; MEPM FE không tạo API backend riêng. Các request GET chỉ đọc, FE06 là login không ghi DB. FE09 đọc AppD nếu có app instance hợp lệ.

| ID | Module đích | Method | Path | Kỳ vọng / điều kiện |
|---|---|---|---|---|
| FE01 | MEPM FE/Nginx | GET | `/healthz` | 200 `ok` |
| FE02 | MEPM FE/Nginx | GET | `/` | 200 HTML UI |
| FE03 | AppLCM lcmcontroller | GET | `/lcmcontroller/v1/health` | 200 `ok` qua proxy |
| FE04 | AppLCM rescontroller | GET | `/rescontroller/v1/health` | 200 `ok` qua proxy |
| FE05 | AppRule Mgr | GET | `/apprulemgr/v1/health` | 200 qua proxy |
| FE06 | AppLCM lcmcontroller | POST | `/lcmcontroller/v1/login` | Header `name: {{mecmUser}}`, `key: {{mecmKey}}`; 200 và `authenticate_id`, post-response lưu `tenantId` |
| FE07 | AppLCM lcmcontroller | GET | `/lcmcontroller/v1/tenants/{{tenantId}}/hosts` | Header `name`/`key` như login; hiện trả 404 `records does not exist` do chưa có host |
| FE08 | AppLCM lcmcontroller | GET | `/lcmcontroller/v2/tenants/{{tenantId}}/packages` | Hiện trả 404 `records does not exist` do chưa có package |
| FE09 | AppRule Mgr | GET | `/apprulemgr/v1/tenants/{{tenantId}}/app_instances/{{appInstanceId}}/appd_configuration` | Chỉ chạy khi có `appInstanceId` thật và AppD; 404 nếu không có |
| FE10 | AppLCM → MEP | GET | `/lcmcontroller/v1/mep/services` | 200 JSON liệt kê dịch vụ MEP local; post-response lưu `appInstanceId` đầu tiên |
| FE11 | AppLCM → MEP | GET | `/lcmcontroller/v1/mep/subscribe_statistic` | 200 JSON thống kê subscription |
| FE12 | AppLCM → MEP | GET | `/lcmcontroller/v1/mep/kong_log` | Kiểm tra số liệu Kong; bản MEP hiện có thể trả body lỗi không phải JSON nếu thiếu log |

Import collection và environment ở `postman/`. Collection có `guard-credentials.js` ở folder MECM data để truyền header như frontend; FE06 dùng `save-login-post-response.js` để lưu tenant. Không dùng Bearer token MEP Agent; nếu môi trường MECM của bạn đã cấu hình `mecmToken`, kiểm tra cơ chế auth của từng backend trước khi thay header.

`FE07`/`FE08` hiện trả 404 khi DB trống; đó là phản hồi từ AppLCM qua proxy, không phải lỗi định tuyến Nginx. `FE09` phụ thuộc AppD đã tạo ở MEP và AppRule Mgr. `FE12` hiện không được tính vào smoke pass vì backend MEP local có thể trả HTTP 200 với body `runtime error...` thay vì JSON; UI chỉ bỏ qua biểu đồ số lần gọi trong trường hợp này. Xem checklist đầy đủ của AppLCM và AppRule Mgr trong hai repo tương ứng để test create/update/delete.
