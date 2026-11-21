# Dùng Postman

Import `inventory-local.postman_collection.json` và `inventory-local.postman_environment.json`, chọn environment. Điền `mecmToken` là JWT từ User Management BE U02, `tenantId` là `userId` của tenant trong token, `mepmIp` bằng kết quả `../get-mepm-ip.sh`, `hostIp` bằng `minikube ip`. `mepmPort` trong body đăng ký MEPM là 8080. Nếu token thuộc admin, xem role trên từng request/checklist: North cần `APPSTORE_*`; MECM_ADMIN không tự tương đương APPSTORE_ADMIN.

Collection chia theo Java controller, ID I01–I41 và N01–N08 khớp checklist. Pre-request đặt header `access_token` trên từng request bảo vệ và dừng ngay nếu thiếu token; health được miễn. Đặt Auth Type `No Auth`; không thêm Bearer prefix. Các body JSON là mẫu để chỉnh theo dữ liệu thực, không chạy toàn collection một lượt vì có DELETE. Form-data `file` phải chọn file thủ công: kubeconfig cho Inventory k8sconfig, gói app cho North package. Các API package/system image phía North cần APM/AppO/AppStore; các stack này đã có Compose local riêng, nhưng cần khởi động và kiểm tra kết nối/role/dữ liệu trước khi thử luồng đầy đủ.

Quy trình thử tối thiểu: Ixx GET `/mepms` → Ixx POST `/mepms` (MECM_ADMIN) → GET theo `mepmIp` → tạo host với `mepmIp` rồi GET host. Tạo host sẽ đồng thời gọi AppLCM; nếu AppLCM rate-limit 429 hoặc từ chối tenant/token thì kiểm tra upstream và sửa điều kiện trước khi retry. Endpoint DELETE có tác động dữ liệu, chỉ dùng khi dọn demo.

Tên request trong collection có dạng `ID - chức năng API` và khớp cột **Tên request** trong API checklist; ID/route/script/header/body không thay đổi.
