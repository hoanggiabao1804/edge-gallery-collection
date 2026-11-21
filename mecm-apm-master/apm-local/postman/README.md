# Postman MECM APM

Import `apm-local.postman_collection.json` và `apm-local.postman_environment.json`. Chọn environment, đặt `mecmToken` từ User Management BE U02 và `tenantId` bằng userId của tenant trong token. Collection dùng **No Auth**; pre-request của mỗi API bảo vệ tự thêm `access_token` chứa JWT thuần. AP10 health không cần token. ID AP01–AP18 khớp `../API-TEST-CHECKLIST.md`.

Bắt đầu bằng AP10 health, rồi AP08 list packages. Để upload CSAR demo, build `edge_gallery/mec-apps/dist/mec-hello-app.csar` theo tài liệu `mec-apps/csar/README.md`; ở AP01 chọn file trong form-data. Đặt `hostList={{hostIp}}` là IP Minikube, không đặt JSON array. AP01 thành công trả 202 và script lưu `appPackageId` (64 hex) cùng `appId` (32 hex), `shortPackageId` (32 hex). Chạy AP04 hoặc AP08 để xem bản ghi; distribution là async nên cần xem trạng thái trước khi kết luận thành công. AP06/AP09 là DELETE, chỉ dùng khi dọn demo.

Các request dùng AppStore/repository chỉ chạy khi những service và bản ghi tương ứng đã có. Body JSON hiện là mẫu có thể chỉnh; `appPkgPath` phải là URL package thật nếu dùng nhánh onboard từ AppStore. Với `/apps/sync`, `appId`/`shortPackageId` là ID 32 hex, không lấy nhầm `appPackageId` 64 hex. AP18 đồng bộ từ MEPM/AppLCM cần bản ghi MEPM/host hợp lệ trong Inventory.

Tên request trong collection có dạng `ID - chức năng API` và khớp cột **Tên request** trong API checklist; ID/route/script/header/body không thay đổi.
