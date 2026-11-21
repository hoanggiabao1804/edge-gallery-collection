# Postman cho AppRule Mgr local

Import `apprulemgr-local.postman_collection.json` và `apprulemgr-local.postman_environment.json`, rồi chọn environment đó. Collection có đủ AR01–AR07 như [API checklist](../API-TEST-CHECKLIST.md); base URL mặc định `http://127.0.0.1:38096/apprulemgr`. Script trong file `.js` đã được nhúng vào đúng request của collection bởi `build_collection.py`; không cần dán thêm nếu import collection. Chạy lại `python3 build_collection.py` khi sửa script và import lại collection.

`tenantId` phải là UUID; khi có MECM User Management, dùng `userId` trong token. `appInstanceId` là UUID AppD trên MEP, không phải `serInstanceId` của MP1 service. Có thể tạo UUID mới cho lab bằng `python3 -c 'import uuid; print(uuid.uuid4())'`. AR02 cần app ID và appName chưa trùng. `appRuleTaskId` được script lưu từ response nếu MEP có trả; `expectedDnsTtl` do AR02/AR04 đặt để AR03 kiểm thay đổi.

| Request | Pre-request | Post-response | Ghi chú |
|---|---|---|---|
| AR01 | không | `health-post-response.js` | Kiểm 200 và `ok` |
| AR02, AR04, AR05 | `require-ids.js` | `save-task-post-response.js` | Kiểm UUID, lấy `mecmToken` từ environment, tự gắn `access_token`; Post-response kiểm 200, `configResult=SUCCESS`, lưu task ID |
| AR03 | `require-ids.js` | `get-post-response.js` | Pre-request kiểm UUID và tự gắn `access_token`; Post-response kiểm `appName`, DNS rule và TTL kỳ vọng |
| AR06, AR07 | `require-tenant.js` | `sync-post-response.js` | Pre-request kiểm tenant và tự gắn `access_token`; GET có side effect, chạy có chủ đích |

AR02–AR07 tự lấy `{{mecmToken}}` từ **environment đang chọn** và gắn header `access_token` trong Pre-request; AR01 vẫn chạy không cần token. Sau khi U02 bên User Management cấp token thật, chép `mecmToken` và `tenantId` sang environment AppRuleMgr nếu bạn dùng hai environment khác nhau, rồi import lại collection đã được build. Không bật Auth Type Bearer và không dùng token MEP Agent. Nếu token trống, Pre-request dừng trước khi gửi request. `guard-mecm-token.js` vẫn có thể dùng cho request tự tạo ngoài collection này, nhưng không cần dán thêm vào AR02–AR07.

AR02/AR04 body dùng một DNS rule với domain `.test.` riêng theo `appInstanceId`, bởi MEP từ chối rule rỗng. Hai request gửi `Origin: MEPM` để AR06 trả record; AR04 đổi TTL 30 thành 60 để có thay đổi quan sát được. Với DNS/traffic rule thật, source AppRule Mgr có model riêng và không giữ đầy đủ các trường MEP như `state`; xem [giới hạn](../SOURCE-CHANGES.md). Sau AR02, chạy AR03 rồi AR06; sau AR04, chạy lại AR03 rồi AR06; AR05 và AR07 chạy cuối. AR06/AR07 làm thay đổi trạng thái sync trong DB. Nếu MEP trả lỗi, Post-response test sẽ fail và response JSON/log giúp xác định nguyên nhân.
