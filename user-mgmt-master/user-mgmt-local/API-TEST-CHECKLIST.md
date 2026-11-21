# API test checklist: User Management BE

Base URL local: `http://127.0.0.1:38067` (`{{userMgmtBase}}`). Kiểm kê dưới đây dựa trên **toàn bộ `@GetMapping`, `@PostMapping`, `@PutMapping`, `@DeleteMapping` trong 5 controller** của source hiện tại: **17 endpoint**. Chưa endpoint nào trong bảng này được coi là pass runtime chỉ vì xuất hiện trong source.

## 1. Bộ smoke tích hợp đã có

Collection `postman/user-mgmt-smoke.postman_collection.json` chỉ kiểm tra luồng cấp JWT và liên thông MECM, không phải toàn bộ API User Management.

| ID | Module | Request | Mục đích | Kỳ vọng |
|---|---|---|---|---|
| U01 | User Management / health | `GET /health` | Liveness, lấy `XSRF-TOKEN` | 200 `ok` |
| U02 | User Management / access-token | `POST /v1/accesstoken` | Cấp JWT cho `admin` | 200, `accessToken`, `userId` |
| U03 | MECM AppLCM / lcmcontroller | `GET /lcmcontroller/v1/tenants/{{tenantId}}/hosts` | JWT hợp lệ | 200 hoặc 404 `retCode=31303` nếu chưa có host |
| U04 | MECM AppLCM / lcmcontroller | U03 với JWT sai | JWT sai bị từ chối | 401/403 |
| U05 | MECM AppRuleMgr / apprulemgr | `GET /apprulemgr/v1/tenants/{{tenantId}}/app_instances/{{authProbeAppInstanceId}}/appd_configuration` | JWT hợp lệ | 200 hoặc 404 nếu chưa có AppD |
| U06 | MECM AppRuleMgr / apprulemgr | U05 với JWT sai | JWT sai bị từ chối | 401/403 |

Vì vậy trong 6 request cũ chỉ **2 request là API của User Management**. Bốn request còn lại gọi service khác.

## 2. Toàn bộ endpoint khai báo trực tiếp trong User Management

| ID | Module | Method và path | Nội dung/điều kiện test | Trạng thái local |
|---|---|---|---|---|
| UM01 | HealthCheck | `GET /health` | Kiểm tra service, lấy CSRF cookie | Đã smoke bằng U01 |
| UM02 | AccessTokenController | `POST /v1/accesstoken` | JSON `userFlag`, `password`; `X-XSRF-TOKEN` | Đã smoke bằng U02 |
| UM03 | OAuthServerController | `GET /auth/login-info` | Cần **session đăng nhập** để có thông tin user; khi chưa login có thể 404 | Đã kiểm host: 404 khi chưa login; 200 `username=admin` sau O01 |
| UM04 | OAuthServerController | `GET /auth/logout` | Kết thúc session; chạy cuối cùng | Chưa smoke |
| UM05 | VerificationController | `GET /v1/identity/verifycode-image` | Trả `image/jpeg`; lưu `AUTHSERVERSESSIONID`, đọc mã 4 chữ số bằng mắt | Đã kiểm read-only trên host: 200 `image/jpeg` |
| UM06 | VerificationController | `GET /v1/identity/verifycode-image/precheck?verifyCode={{umVerifyCode}}` | Cùng session với UM05; trả `checkResult`; mã sai bị xóa trong Redis | Chưa smoke |
| UM07 | VerificationController | `POST /v1/identity/sms?verifyCode={{umVerifyCode}}` | JSON `telephone`; cần ảnh mã + session + CSRF | Chưa smoke; SMS đang tắt trong local |
| UM08 | VerificationController | `POST /v1/identity/mail?verifyCode={{umVerifyCode}}` | JSON `mailAddress`; cần ảnh mã + session + CSRF | Chưa smoke; mail đang tắt trong local |
| UM09 | UserController | `POST /v1/users?verifyCode={{umVerifyCode}}` | Đăng ký user mới; JSON `username`, `password`, `company`, `gender`, tùy chọn `telephone`, `mailAddress`; cần ảnh mã + CSRF | Chưa smoke; tạo dữ liệu thật trong DB |
| UM10 | UserController | `POST /v1/users/action/uniqueness` | JSON `username`/`telephone`/`mailAddress`; cần CSRF | Chưa smoke |
| UM11 | UserController | `PUT /v1/users/password` | JSON `type`, `newPassword`, `oldPassword` hoặc mã xác minh; cần session/CSRF | Chưa smoke; thay mật khẩu thật |
| UM12 | UserController | `POST /v1/users/list` | JSON `queryCtrl` bắt buộc, ví dụ `{"queryCtrl":{"offset":0,"limit":10}}`; cần session **admin** + CSRF | Chưa smoke |
| UM13 | UserController | `PUT /v1/users/{{umUserId}}` | Cập nhật thông tin user; user đó hoặc `admin`, session + CSRF | Chưa smoke; thay dữ liệu thật |
| UM14 | UserController | `PUT /v1/users/settings/{{umUserId}}` | Thay toàn bộ `permissions`; chỉ `admin`, session + CSRF; gửi đủ role của user test | Chưa smoke; thay dữ liệu thật |
| UM15 | UserController | `PUT /v1/users/status/{{umUserId}}/disallow` | Khóa user; chỉ `admin`, session + CSRF | Chưa smoke; thay dữ liệu thật |
| UM16 | UserController | `PUT /v1/users/status/{{umUserId}}/allow` | Mở user; chỉ `admin`, session + CSRF | Chưa smoke; thay dữ liệu thật |
| UM17 | UserController | `DELETE /v1/users/{{umUserId}}` | Xóa user; chỉ `admin`, session + CSRF | Chưa smoke; **chạy cuối cùng**, chỉ dùng user test |

`{{mecmToken}}` của UM02 dùng cho AppLCM/AppRuleMgr qua header `access_token`; nó **không tự tạo phiên đăng nhập** cho các API User Management cần `AUTHSERVERSESSIONID`. Để test UM03/UM04/UM11–UM17, gọi UM05 để lấy mã ảnh mới, rồi dùng `POST /login` (form data `username`, `password`, `verifyCode`, header `X-XSRF-TOKEN`) trong cùng session, giữ cookie jar của Postman ở `127.0.0.1`. UM09/UM07/UM08 cần mã ảnh UM05 và query parameter **`verifyCode`**, không phải field JSON. UM06 chỉ là precheck; mã sai sẽ xóa mã cũ và cần gọi UM05 lại. Sau khi dùng mã cho UM07/UM08/UM09, tạo mã mới trước lần tiếp theo. SMS/mail hiện đang cấu hình tắt: API có thể phản hồi thành công nhưng không chứng minh nhà cung cấp SMS/mail hoạt động.

Kiểm tra trên host đã xác nhận O01 login admin 200 sau U01 → UM05 (captcha) → O01; UM03 sau đó trả `username=admin`. Kiểm tra read-only đã xác nhận `/health` 200, `/auth/login-info` 404 khi chưa login, `/oauth/token_key` 200, và `/v1/identity/verifycode-image` 200 `image/jpeg`. Các route ghi “chưa smoke” là **đã xác nhận từ source, chưa được xác nhận end-to-end trên container**. Nếu muốn chứng minh từng route, chạy collection `postman/user-mgmt-api.postman_collection.json` từng request theo hướng dẫn của nó. Không chạy hàng loạt UM11–UM17 với tài khoản admin seed.

## 3. Route do Spring Security OAuth2 cung cấp

Các route sau được cấu hình trong `SecurityConfig`/`AuthServerConfig`, không có `@*Mapping` trong controller nên **không cộng vào con số 17**:

| ID | Module | Request | Cần gì |
|---|---|---|---|
| O01 | Spring Security | `POST /login` | Form `username`, `password`, `verifyCode` từ UM05, CSRF; tạo `AUTHSERVERSESSIONID`; đã kiểm host 200 |
| O02 | Spring OAuth2 | `GET /oauth/authorize` | Browser/session login, `response_type=code`, `client_id=mecm-fe`, `redirect_uri` đã đăng ký |
| O03 | Spring OAuth2 | `POST /oauth/token` | `grant_type=authorization_code`, code + redirect URI + OAuth client secret |
| O04 | Spring OAuth2 | `GET /oauth/token_key` | Public key của OAuth token; không cần client secret; **đã kiểm host 200** |
| O05 | Spring OAuth2 | `POST /oauth/check_token` | Token cần kiểm và xác thực OAuth client |

OAuth client `mecm-fe` là client bật trong local; redirect URI cấu hình là `http://127.0.0.1:38200/login`. OAuth flow là `authorization_code`, không phải `password` grant. `O02`/`O03` phụ thuộc browser/MEPM FE và client secret, khác luồng cấp JWT trực tiếp ở UM02. Ngoại trừ O04 đã phản hồi 200, các route OAuth còn lại mới được xác nhận từ cấu hình và thư viện framework, chưa được smoke toàn tuyến.

## 4. Thứ tự Postman hợp lý

1. Chạy U01–U02 cho JWT MECM (và U03–U06 nếu muốn kiểm liên thông).
2. Chạy UM05, đọc mã JPEG, nhập `umVerifyCode`; chạy UM06 để kiểm session/mã ảnh.
3. Chạy UM10; sau đó UM09 để tạo **user test riêng**, lưu `umUserId`. UM07/UM08 chỉ test thêm nếu cần; phải tạo lại mã ảnh cho mỗi request.
4. Chạy UM05 lấy mã mới rồi O01 bằng tài khoản admin (`umLoginUsername=admin`, `umLoginPassword` rỗng để lấy `userMgmtAdminPassword`, form `verifyCode={{umVerifyCode}}`), rồi UM03 và UM12. Nếu test UM13–UM16, dùng `umUserId` của user test. UM11 chỉ dùng user test và mật khẩu riêng.
5. Chạy UM17 nếu muốn dọn user test; UM04 để logout. O02–O05 là luồng OAuth riêng và cần test sau khi xác nhận FE/redirect URI.

Nguồn đối chiếu: `src/main/java/org/edgegallery/user/auth/controller/` (5 controller), `config/security/SecurityConfig.java`, `config/security/AuthServerConfig.java`, `config/filter/UserMgmtRequestFilter.java`. Bộ local hiện tại chưa bật SMS/mail và chưa xác thực end-to-end mọi route; cần phân biệt **API tồn tại** với **API đã pass test**.
