# Postman — AppStore FE local

Import `appstore-fe-local.postman_collection.json` và `appstore-fe-local.postman_environment.json`, chọn environment. Base mặc định `http://127.0.0.1:38198`. Danh sách AF01–AF09 và kết quả mong đợi: [API-TEST-CHECKLIST.md](../API-TEST-CHECKLIST.md).

Chạy AF01–AF04 rồi điền `appstoreUsername`, `appstorePassword` (nên để Current/secret value, không export). AF04 lưu `appstoreXsrfToken`; giữ cookie jar cho `127.0.0.1`. Chạy AF05: pre-request thêm `X-XSRF-TOKEN`, post-response xác nhận role `APPSTORE_*` rồi lưu `appstoreToken`. Chạy AF06–AF09; AF08 pre-request thêm header `access_token`, **không** bật Auth Type Bearer Token. User Management và AppStore BE dùng header/protocol này. Token MECM Agent/MEP không thay thế JWT User Management có quyền AppStore.

`generate_collection.py` sinh lại collection từ các JS script; chạy `python3 generate_collection.py` sau khi sửa script. Để test API nghiệp vụ đầy đủ, import collection trong `appstore-be-master/appstore-local/postman/` và dùng JWT có quyền đúng route. AF09 là dữ liệu giả tương thích UI, không phải API response-code production.

Lưu ý lab hiện tại: mật khẩu admin trong DB User Management đã khác mật khẩu `.env` lúc seed, nên AF05 với giá trị `.env` trả 401. Hãy dùng mật khẩu đang có hiệu lực hoặc tài khoản có role AppStore.

Tên request có dạng `ID - chức năng API`, trùng cột **Tên request** trong API checklist.
