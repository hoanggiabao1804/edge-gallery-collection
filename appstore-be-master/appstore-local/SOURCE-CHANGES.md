# Source changes

Không sửa file nào ngoài `appstore-local/`. Không có source patch. Dockerfile build source gốc nguyên trạng; `dependencies/eg-parent-pom.xml` là bản sao parent POM cần cho Maven, không phải bản sửa source AppStore. Mọi địa chỉ, mật khẩu và tích hợp được đưa qua biến môi trường của Compose. Nếu sau này cần patch source, đặt file `.patch` trong `appstore-local/patches/`, áp dụng chỉ trong Docker build và cập nhật tài liệu này.
