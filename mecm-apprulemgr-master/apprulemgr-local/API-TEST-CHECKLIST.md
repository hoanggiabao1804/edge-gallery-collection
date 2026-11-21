# MECM AppRule Mgr API test checklist

Nguồn route thực tế: `routers/router.go`. Base URL: `{{appruleBase}} = http://127.0.0.1:38096/apprulemgr`. Tất cả 7 request thuộc module `apprulemgr`; thay UUID trong URL bằng biến Postman.

| ID | Method | Path sau base | Module/handler | Mục đích | Điều kiện |
|---|---|---|---|---|---|
| AR01 | GET | `/v1/health` | `AppRuleController.HealthCheck` | Liveness/readiness HTTP | Chạy ngay; trả `ok` |
| AR02 | POST | `/v1/tenants/:tenantId/app_instances/:appInstanceId/appd_configuration` | `AppRuleController.CreateAppRuleConfig` | Tạo AppD trên MEP và lưu record | MEP MM5 reachable, ID mới, body AppD |
| AR03 | GET | cùng path AR02 | `AppRuleController.GetAppRuleConfig` | Đọc AppD từ MEP | AppD đã có |
| AR04 | PUT | cùng path AR02 | `AppRuleController.UpdateAppRuleConfig` | Sửa AppD trên MEP | AppD đã có, body đầy đủ |
| AR05 | DELETE | cùng path AR02 | `AppRuleController.DeleteAppRuleConfig` | Xóa AppD trên MEP | Chạy cuối; thay đổi DB/MEP |
| AR06 | GET | `/v1/tenants/:tenantId/app_instances/appd_configuration/sync_updated` | `AppRuleController.SynchronizeUpdatedRecords` | Trả record cập nhật cho MECM | **Có side effect:** đánh dấu đã sync |
| AR07 | GET | `/v1/tenants/:tenantId/app_instances/appd_configuration/sync_deleted` | `AppRuleController.SynchronizeDeletedRecords` | Trả record xóa cho MECM | **Có side effect:** xóa stale records |

## Chuẩn bị ID và body

- `tenantId`: UUID; khi có MECM User Management, phải là `userId` trong JWT. Lab chưa tích hợp token có thể dùng `python3 -c 'import uuid; print(uuid.uuid4())'`.
- `appInstanceId`: UUID của AppD trên MEP. Dùng UUID mới cho AR02; nếu đã tạo AppD trực tiếp bằng MEP M01, dùng đúng app ID đó cho AR03/AR04. `serInstanceId` của service MP1 không phải ID này.
- `appName`: tên AppD chưa trùng tên AppD khác. Nếu environment để trống, pre-request tạo `apprule-<8 ký tự đầu appInstanceId>`; đổi nếu MEP báo duplicate.
- AR02 body có một DNS rule ID/domain riêng theo `appInstanceId`, IP mẫu `192.0.2.10`, TTL 30. MEP từ chối body không có DNS/traffic rule. Collection gửi `Origin: MEPM` ở AR02/AR04 để AR06 có record đồng bộ.
- AR04 gửi lại body đầy đủ với TTL 60; sau đó chạy AR03 để thấy thay đổi. Không dùng patch body từng trường vì MEP nhận toàn bộ AppD.
- Nếu muốn thử DNS/traffic rule của app thật, dùng payload phù hợp schema MEP M01 trong `mep-master/mep-local/API-TEST-CHECKLIST.md`; upstream AppRule Mgr không lưu đầy đủ mọi thuộc tính (ví dụ `state`) trong DB sync.

## Thứ tự chạy

1. AR01, rồi xác minh từ container `wget -qO- http://mep-mm5.mep/healthcheck`.
2. Điền `tenantId`, `appInstanceId`, `appName` trong environment. Chạy AR02. Response phải `configResult=SUCCESS`, script lưu `appRuleTaskId` nếu có.
3. Chạy AR03, AR04, AR03 lần nữa. Sau AR04, `appDNSRule[0].ttl` phải là `60`.
4. Nếu cần kiểm sync, chạy AR06 sau AR02 hoặc AR04, và AR07 sau AR05. AR06 chỉ trả record có `Origin=MEPM` và `syncStatus=false`; hai GET này tiêu thụ trạng thái sync nên không nằm trong smoke mặc định.
5. Chạy AR05 cuối cùng; AR03 sau đó sẽ không còn trả AppD thành công.

Source AppRule Mgr gọi MEP MM5 rồi tự poll task, vì vậy Postman không cần gọi MEP M05 riêng để hoàn tất AR02/AR04/AR05. Nếu request timeout, xem log `apprulemgr` và task MM5. Endpoint trực tiếp đọc header `access_token`; sau khi chạy `user-mgmt-master/user-mgmt-local/connect-mecm.sh`, có thể lấy `mecmToken` thật từ U02 và gắn script `guard-mecm-token.js` cho AR02–AR07. Collection lab cũ không tự gắn token; không bật Auth Type Bearer và không dùng MEP Agent token.
