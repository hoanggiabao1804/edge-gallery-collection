# Validation (2026-11-20)

- `docker compose up -d --build`: Maven build `BUILD SUCCESS`, không patch source; APM và PostgreSQL healthy.
- `GET /apm/v1/health`: 200 `ok`; request list packages không `access_token`: 401, đúng filter nguồn.
- Từ MECM North đến `http://mecm-apm:8092/apm/v1/health`: 200. Từ APM đến `http://inventory:8093/inventory/v1/health`: 200. Từ APM đến User Management BE và ServiceCenter: 200. Log ServiceComb báo đăng ký `mecm-apm` thành công.
- `apmdb` khởi tạo sáu bảng theo migration SQL nguồn.
- Chưa xác minh AP01 onboarding/distribution hoặc request có JWT vì mật khẩu admin lưu trong `.env` User Management cũ không còn khớp account hiện hành. Không reset credential/dữ liệu user. AppLCM/AppRuleMgr upstream đang trả 429 ở thời điểm kiểm tra Inventory trước đó, nên các bước distribution cần kiểm lại rate-limit khi có token.
- `PUSH_IMAGE=false` đã cấu hình để không cố push Docker image ra registry; đây không phải xác nhận image đã sẵn trên Minikube.

Lặp lại kiểm tra an toàn với `python3 smoke.py`. Có token hợp lệ: `python3 smoke.py --tenant-id <UUID> --token-file /path/to/token.txt`.

Cập nhật sau khi dựng AppO: rate-limit 429 ở AppLCM/AppRuleMgr đã được xóa bằng restart các API upstream; health hiện trả 200 qua MEPM proxy.
