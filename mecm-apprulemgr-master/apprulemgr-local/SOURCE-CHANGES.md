# Source checkout và patch build

Không sửa `main.go`, `controllers/`, `models/`, `routers/`, `util/`, `conf/` trong checkout upstream. `Dockerfile` copy source sang stage `patched-source`, rồi áp dụng patch với `--fuzz=0 --forward`; nếu upstream đổi làm patch không khớp, build fail thay vì tự sửa source.

| Patch | File trong image | Dòng logic được đổi | Lý do |
|---|---|---|---|
| `patches/apprulemgr.patch` | `util/util.go` | Thêm `GetMepScheme()` và dùng nó ở `CreateAppdRuleUrl`, `CreateTaskQueryUrl` | MM5 local là HTTP trên Docker network; upstream luôn tạo URL HTTPS. Mặc định không có `MEP_SCHEME` vẫn là HTTPS. |
| `patches/apprulemgr.patch` | `models/appd_rule_config.go` | Hai JSON tag `appDnsRule` -> `appDNSRule` | Khớp chính xác JSON contract của MEP MM5 và giữ key nhất quán ở request, response, sync. |
| `patches/apprulemgr.patch` | `controllers/rulemgr.go` | `DeleteAppRuleConfig` và `HandleAppRuleConfig` trả ngay khi MM5 trả HTTP khác 200 | Tránh ghi AppD/stale record local cho request bị MEP từ chối. |

`entrypoint.py` chỉ viết bản cấu hình runtime vào `/usr/app/conf/app.conf` bên trong container; không sửa `conf/app.conf` upstream. `.env` được tạo trong `apprulemgr-local`, được bỏ qua bởi `.gitignore` và build context. MEP public CA được bind mount read-only; private key không được dùng.

Các vấn đề upstream chưa sửa trong patch này: JWT validator chấp nhận token trống và xử lý `token.Valid` sai; `JWT_PUBLIC_KEY` chưa được tích hợp User Management; `AppdRule`/rule records không lưu toàn bộ trường AppD như `state`. Khi triển khai auth hoặc payload rule đầy đủ, cần patch riêng, cập nhật bảng này và kiểm thử lại. Không coi cấu hình lab loopback này là triển khai production.

## Tích hợp User Management BE (2026-11-14)

`patches/apprulemgr-auth.patch` được áp dụng trong `Dockerfile` sau patch hiện có. Patch sửa `util/util.go` trong image để parse RSA public PEM và chỉ nhận token có chữ ký/claims hợp lệ. `JWT_PUBLIC_KEY` được cấp qua `user-mgmt-master/user-mgmt-local/compose.apprulemgr-auth.yaml`. Source `util/` trên host không đổi. Ghi chú ở trên mô tả trạng thái **trước** lần tích hợp này. Xem `../../user-mgmt-master/user-mgmt-local/SOURCE-CHANGES.md`.
