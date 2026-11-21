# AppStore FE local: API test checklist

FE chỉ có route tĩnh, proxy và form login; toàn bộ API nghiệp vụ AppStore nằm trong [collection AppStore BE](../../appstore-be-master/appstore-local/postman/). Import [collection FE](postman/appstore-fe-local.postman_collection.json) và [environment](postman/appstore-fe-local.postman_environment.json). `appstoreFeBase` mặc định là `http://127.0.0.1:38198`.

| ID | Tên request | Module | Method và path | Mục tiêu / kết quả mong đợi |
|---|---|---|---|---|
| AF01 | Check AppStore FE health | FE / Nginx | GET `/healthz` | 200 `ok`, chỉ xác minh Nginx. |
| AF02 | Load AppStore dashboard HTML | FE / SPA | GET `/` | 200 HTML Vue. |
| AF03 | Open local login form | FE / login | GET `/local-login.html` | 200 HTML form lab. |
| AF04 | Get User Management CSRF cookie | User Management proxy | GET `/health` | 200 `ok` và cookie `XSRF-TOKEN`; chạy trước AF05. |
| AF05 | Get AppStore JWT from User Management | User Management proxy | POST `/v1/accesstoken` | JSON `userFlag`, `password`, header `X-XSRF-TOKEN`; nhận JWT có role APPSTORE. |
| AF06 | Check AppStore BE through FE proxy | AppStore proxy | GET `/mec-appstore/health` | 200 `ok` từ AppStore BE. |
| AF07 | List public pullable packages | AppStore public | GET `/mec-appstore/mec/appstore/v1/packages/pullable` | 200, có thể là `[]`. |
| AF08 | List protected AppStore applications | AppStore protected | GET `/mec-appstore/mec/appstore/v1/apps` | Có `access_token` hợp lệ; status phụ thuộc role/data BE. Không token là 401. |
| AF09 | Load gateway error-code placeholder | FE / gateway compatibility | GET `/mec/res/v2/error-info?modules=...` | 200 JSON locale rỗng; **chỉ là placeholder UI**. |

AF05 cần username/password User Management thật đã được cấp role AppStore; không có tài khoản mặc định mới trong FE. Script AF04 lưu CSRF; AF05 pre-request thêm header và post-response lưu `appstoreToken`; AF08 pre-request thêm `access_token`. Để test các thao tác package/order/publish, dùng bộ API 81 route của AppStore BE cùng token và xem dependency/role tương ứng.
