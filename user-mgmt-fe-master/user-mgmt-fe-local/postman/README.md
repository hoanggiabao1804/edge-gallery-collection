# Postman cho User Management FE local

Import `user-mgmt-fe-local.postman_environment.json` và `user-mgmt-fe-local.postman_collection.json`. Collection chỉ kiểm luồng UI qua Nginx proxy; API BE đầy đủ vẫn ở `user-mgmt-master/user-mgmt-local/postman/`.

1. Đọc `USER_MGMT_ADMIN_PASSWORD` từ `user-mgmt-master/user-mgmt-local/.env`, đặt **Current value** của `umfeAdminPassword`; giữ trống trong file environment khi export/chia sẻ.
2. Chạy FE01–FE04. FE03 tự lưu `XSRF-TOKEN` thành `umfeXsrf`; FE04 trả JPEG, đọc bốn số và nhập `umfeVerifyCode`. Bật cookie jar của Postman để giữ `AUTHSERVERSESSIONID` trên `127.0.0.1`.
3. FE05 tùy chọn để precheck; nếu mã sai, chạy FE04 lại. FE06 login với form-urlencoded (Spring Security cũng nhận multipart do FE gửi), FE07 phải trả `username=admin`, FE08 phải trả `userList`.
4. FE09 logout sau khi hoàn tất. Nếu muốn kiểm lại FE07 thì phải lấy CAPTCHA mới và login lại.

Request FE06/FE08 có pre-request script chèn `X-XSRF-TOKEN`; **Auth Type = No Auth**. Không dán `mecmToken` vào Authorization Bearer: JWT U02 của BE không tạo session browser. Để test các request UM01–UM17/O01–O05 qua FE, import collection BE rồi đổi `userMgmtBase` sang `http://127.0.0.1:38068`, giữ nguyên script của collection BE.
