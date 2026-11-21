# Thay đổi source khi build

Không sửa file trong `user-mgmt-master/src/` hay checkout upstream của AppLCM/AppRuleMgr.

| File local | Source trong image | Thay đổi | Lý do |
|---|---|---|---|
| `dependencies/eg-parent-pom.xml` | Maven local repository trong build stage | Bản parent POM chính thức `eg-parent` commit `8968fff0bf1a96c47632b4e6f160881f2b369272` | `user-mgmt-be/pom.xml` yêu cầu parent 1.0.0, không có trên Maven Central |
| `.local/usermgmtdb-data.sql` | Spring Boot SQL initializer | Bản sao seed upstream, chỉ thay hash mật khẩu `admin` bằng PBKDF2-SHA256 từ mật khẩu local ngẫu nhiên | Không dùng mật khẩu mặc định trong lab; schema/role giữ nguyên |
| `../../mecm-applcm-master/applcm-local/patches/lcmcontroller-auth.patch` | `lcmcontroller/util/util.go` | Parse RSA public PEM, kiểm method/chữ ký, chỉ chạy claims với token valid; sửa `IsAdminRole` | Validator upstream trả sai nhánh và có thể panic với JWT hợp lệ |
| `../../mecm-applcm-master/applcm-local/patches/k8splugin-auth.patch` | `k8splugin/util/util.go` | Như trên | Xác minh token khi plugin dùng JWT |
| `../../mecm-apprulemgr-master/apprulemgr-local/patches/apprulemgr-auth.patch` | `util/util.go` | Như trên | Xác minh token AppRuleMgr |
| Hai Dockerfile local của AppLCM/AppRuleMgr | Docker build stage | Thêm lệnh áp dụng `*-auth.patch` | Giữ source checkout clean |

`JWT_PUBLIC_KEY` được đưa vào các container Go bằng Compose override; User Management đọc public/encrypted-private PEM từ volume và ký JWT bằng cùng cặp khóa. Patch validator có `return error` khi token rỗng **nếu handler gọi validator**. AppLCM có một số route còn chọn nhánh `name`/`key` trước khi gọi validator; migration sang JWT-only toàn bộ API là việc khác.

Patch không thêm OAuth grant mới. `/v1/accesstoken` là API nguồn đã có sẵn, dùng tài khoản thật trong database. Chính sách CSRF được giữ nguyên; Postman/smoke lấy cookie trước rồi gửi `X-XSRF-TOKEN`.
