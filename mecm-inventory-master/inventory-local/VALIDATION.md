# Validation (2026-11-20)

- `docker compose up -d --build`: hai Maven module build thành công, không patch nguồn.
- Compose: PostgreSQL, Inventory, MECM North, `mepm-proxy` đều `healthy`.
- `GET /inventory/v1/health` và `GET /north/v1/health`: HTTP 200 `ok`.
- `GET /inventory/v1/mepms` và `GET /north/v1/mechosts` không token: HTTP 401, xác nhận filter bảo vệ.
- Inventory gọi được User Management BE và North gọi được Inventory; hai ứng dụng đăng ký ServiceCenter theo log.
- Proxy resolve được AppLCM và AppRuleMgr, nhưng lúc kiểm thử cả hai upstream trả **429** cả khi gọi trực tiếp từ host. Đây là giới hạn rate-limit của hai stack đang chạy, chưa thể kết luận host/sync request end-to-end thành công.
- Chưa thử request có JWT hợp lệ: mật khẩu admin trong `.env` User Management cũ không còn khớp tài khoản đang chạy (`password incorrect` trong log). Không reset credential/dữ liệu người dùng. Dùng token mới từ login hiện hành rồi thử Postman hoặc `smoke.py --token-file`.
- North package/system images chưa thể kiểm thử end-to-end khi APM/AppO/AppStore chưa triển khai.

Kiểm tra cấu hình: `docker compose -f compose.yaml config`; kiểm tra nhanh lại bằng `python3 smoke.py`.

Cập nhật sau khi dựng AppO: phát hiện 429 do rate-limit lưu reset timestamp theo đồng hồ trước khi host lùi khoảng 5 giờ. Restart `lcmcontroller`, `rescontroller`, `apprulemgr` đã đưa health về 200. Proxy được đổi sang Docker DNS động, và AppO gọi cả ba upstream qua proxy đều 200.
