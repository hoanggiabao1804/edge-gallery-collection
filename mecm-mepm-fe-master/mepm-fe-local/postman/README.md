# Postman cho MEPM FE local

Import `mepm-fe-local.postman_collection.json` và `mepm-fe-local.postman_environment.json`. Chọn environment; `feBase` mặc định `http://127.0.0.1:38200`.

Chạy FE01–FE06 để xác nhận UI/proxy/login. FE06 có post-response script lưu `authenticate_id` vào `tenantId`. FE10 lưu `_links.appInstanceId` của service đầu tiên vào `appInstanceId`. Sau đó chạy FE07–FE09 để lấy dữ liệu LCM/AppRule Mgr; FE09 có thể 404 nếu app được chọn chưa có AppD. FE10–FE11 chứng minh đường đi FE → LCM → MEP. FE12 kiểm tra Kong log, có thể nhận body lỗi từ MEP local dù status 200.

`mecmUser=admin`, `mecmKey` rỗng là seed của AppLCM local hiện tại. Nếu đổi key, điền giá trị mới vào environment và giữ biến ở trạng thái private trong Postman. Folder `MECM data` áp dụng pre-request script `guard-credentials.js` cho FE07–FE09; các request health không cần auth. Dùng request FE06 để lấy tenantId đúng thay vì gõ UUID tùy ý.

Các script nguồn độc lập trong thư mục này để dễ copy cho collection Postman tự tạo. FE06 dùng `save-login-post-response.js`, FE10 dùng `save-mep-app-id-post-response.js`, FE07–FE09 dùng `guard-credentials.js` ở folder pre-request.
