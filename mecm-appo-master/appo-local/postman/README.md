# Postman MECM AppO

Import `appo-local.postman_collection.json` và `appo-local.postman_environment.json`. Chọn environment, điền `mecmToken` lấy từ User Management BE U02, `tenantId` đúng userId trong token, `hostIp` từ `minikube ip`, `appId` và `appPackageId` từ APM, sau đó dùng Auth Type **No Auth**. Script pre-request tự thêm header `access_token` dạng JWT thuần cho từng request bảo vệ; AO08 health không cần. Checklist `../API-TEST-CHECKLIST.md` ánh xạ AO01–AO46.

Thứ tự demo vòng đời: AO08 health → AO17 list DB → AO01 create → AO16/AO03 xem trạng thái → AO02 instantiate → AO16/AO03 kiểm tra lại → AO13/AO14 rule → AO04 terminate khi muốn dọn. AO01 body cần `appPackageId` (64 hex từ APM), `appId` (32 hex từ APM), `appName`, `appInstanceDescription`, `mecHost`. HTTP 202 trả `response.app_instance_id`; test script lưu vào `appInstanceId`. AppO chạy BPMN bất đồng bộ nên xem trạng thái và log trước mỗi bước tiếp theo.

Các body mẫu trong nhóm Resource Manager phải điều chỉnh theo VIM/plugin thật, đặc biệt ID image, flavor, server và mạng. Với Minikube, không chạy tuần tự AO22–AO46 như một smoke test vì phần lớn là thao tác VM/OpenStack không có backend phù hợp. Các request DELETE/terminate là thao tác thay đổi dữ liệu, chỉ dùng khi có chủ ý. Nếu nguồn AppLCM/AppRuleMgr/ResController trả 429 sau khi đồng hồ host thay đổi, kiểm tra upstream trực tiếp; đó không chứng minh lỗi kết nối AppO.

Tên request trong collection có dạng `ID - chức năng API` và khớp cột **Tên request** trong API checklist; ID/route/script/header/body không thay đổi.
