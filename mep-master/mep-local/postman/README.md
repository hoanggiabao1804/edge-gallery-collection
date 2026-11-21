# Scripts Postman cho checklist MEP

Các script này hỗ trợ 56 request trong [API-TEST-CHECKLIST.md](../API-TEST-CHECKLIST.md).
Không tự gửi request khác, không tự chạy DELETE và không tự chuyển thứ tự Collection Runner.
Chưa chạy toàn bộ API trong Postman; các script được kiểm tra logic bằng dữ liệu giả lập.

## Cài đặt một lần

1. Đặt request trong một collection và đặt tên bắt đầu bằng ID checklist, ví dụ
   `P02 - Register service`, `M01 - Create AppD`, `A02 - Token`.
2. Collection → Authorization = **No Auth**. Với các request cũng chọn No Auth
   hoặc Inherit auth from parent; script tự gắn header. Xóa header Authorization cũ trùng lặp.
3. Collection → Scripts → Pre-request: dán [collection-pre-request.js](collection-pre-request.js).
4. Collection → Scripts → Post-response: dán [collection-post-response.js](collection-post-response.js).
5. Riêng A02 giữ [A02-pre-request.js](A02-pre-request.js) và
   [A02-post-response.js](A02-post-response.js) ở **cấp request** như trước.
6. Chọn environment chứa biến theo checklist. Lưu các biến do script quản lý ở environment,
   tránh tạo biến cùng tên ở local/data scope ghi đè giá trị. AK/SK/token giữ riêng tư.
7. URL, method và body vẫn dùng bảng/mẫu trong checklist. Script không sửa body.

Nếu không đặt ID ở đầu tên, hai script collection sẽ bỏ qua request đó.
Tên request cần giữ đúng ID tương ứng method/URL; script không suy ra ID từ URL.
Collection script chạy trước request script theo [thứ tự Postman](https://learning.postman.com/latest-v-12/docs/tests-and-scripts/write-scripts/intro-to-scripts).

## Mapping script và biến

| Request | Pre-request tự xử lý | Post-response tự xử lý |
|---|---|---|
| A02 | Ký mới SDK-HMAC-SHA256, date, Host, Authorization | Lưu `token`, xóa token cũ nếu lấy token thất bại |
| A03/A04/A05 | `X-Real-Ip` | Kiểm tra HTTP 200; A03/A05 thành công xóa token cũ để lấy lại bằng A02 |
| P02 | Bearer token | Lưu `serviceId`, endpoint và `serviceGatewayUrl` nếu nhận đúng gateway URI |
| P04/P05 | Bearer token | Kiểm tra serviceId, cập nhật endpoint trả về |
| P12 | Bearer token | Lưu `serviceSubscriptionId` từ JSON hoặc Location |
| P16 | Bearer token | Lưu `terminationSubscriptionId` riêng |
| P21/P22 | Bearer; P22 dùng If-Match khi bật | Lưu `dnsEtag` nếu response có; nếu không có thì xóa giá trị cũ |
| P24/P25 | Bearer; P25 dùng If-Match khi bật | Lưu `trafficEtag` nếu response có; nếu không có thì xóa giá trị cũ |
| P30 | Bearer và `callbackReference` | Kiểm tra 204; vẫn phải xác minh receiver nhận payload |
| Các P khác, trừ P01 | Bearer token | Kiểm tra status thành công tương ứng |
| M01/M03/M04 | `X-AppInstanceId` khi URL dùng `{{appId}}` | Lưu `taskId`, `taskResult`, `taskPhase`, `taskDetails`, `taskDone` |
| M05 | Kiểm tra biến taskId đã điền trong URL | Cập nhật trạng thái task; FAILURE làm test fail |
| M02 | `X-AppInstanceId` | Kiểm tra AppD; chỉ suy ra dnsRuleId/trafficRuleId nếu chưa đặt và có đúng một rule |
| M06 | Không cần dữ liệu động mới | Chọn capability có ID bằng `serviceId` của P02; lưu `capabilityId` |
| M08 | `X-AppInstanceId` | Kiểm tra 200, xóa token local sau termination thành công |
| M09 | Tạo `startedAtMs` mới mỗi lần gửi | Kiểm tra 200 |
| C02 | `access_token` từ `mecmToken` | Kiểm tra 200; vẫn cần Inventory thật |
| Các request còn lại | Kiểm tra placeholder URL/body; JSON Content-Type khi raw body | Kiểm tra status thành công theo checklist |

P01/A01/D01/E01/E02/E03/C01 và các thao tác DNS không cần ký request.
Không cần tạo thêm 56 file script giống nhau: hai script collection dispatch theo ID.
Script chỉ kiểm tra status cho các response không có dữ liệu cần chuyển sang request khác;
các kiểm tra nội dung/chức năng sâu vẫn làm theo checklist.

`serviceGatewayUrl` là biến tiện dùng để gọi route động sau P02/P04. Tạo request GET riêng
với URL `{{serviceGatewayUrl}}`, tự đặt Bearer `{{token}}` vì request ngoài danh sách ID
không được script collection xử lý. Đây là bài chuyển tiếp tới DNS health upstream của B2.

## Tạo ứng dụng test mới (tùy chọn)

Ở **A03 → Scripts → Pre-request**, có thể dán
[A03-new-test-app-pre-request.js](A03-new-test-app-pre-request.js).
Trong environment mới, để trống cả `appId`, `ak`, `sk`. Script sẽ sinh UUID, AK 20 ký tự,
SK 64 ký tự bằng Web Crypto và giữ nguyên ở những lần gửi sau.

- Body A03 dùng B1 với `{{ak}}`, `{{sk}}`; URL dùng `{{appId}}`.
- Collection pre-request cho phép ba placeholder này chưa được điền ở A03 để
  script cấp request tạo chúng sau đó. Nếu không dùng script tùy chọn, phải tự điền đủ.
- Nếu đang có đầy đủ appId/AK/SK bootstrap thì script giữ nguyên, **không tạo app mới**.
  Muốn test app riêng, dùng environment mới để không cập nhật/xóa app bootstrap.
- Không dùng random dynamic variables trực tiếp cho credential trong body: chúng có thể
  thay đổi mỗi lần gửi, khiến A02 dùng khác credential đã lưu.

## AppD và ETag

Sau M01/M03/M04, gửi M05 nhiều lần cho đến khi `taskDone = true` và
`taskResult = SUCCESS`. Script không auto-poll và không tự chạy bước tiếp theo.
`PROCESSING` là trạng thái hợp lệ của request đọc task, chưa phải workflow hoàn tất.
`FAILURE` được lưu cùng Detailed vào `taskDetails` và làm test fail.
M05 trả lỗi sẽ xóa trạng thái task cũ nhưng giữ taskId để bạn thử lại.

`useIfMatch` mặc định bỏ trống/false. Khi đặt thành `true`, P22 lấy `dnsEtag` và P25 lấy
`trafficEtag`; nếu thiếu thì script báo lỗi. Giữ nguyên dấu ngoặc kép của ETag.

Trong source hiện tại GET rule không đặt ETag rõ ràng; một số nhánh PUT có trả ETag.
Ngoài ra traffic PUT tạo ETag từ toàn AppD sau cập nhật nhưng bước If-Match so sánh hash
của riêng traffic rule. Vì vậy ETag nhận được có thể bị server từ chối ở lần PUT tiếp.
Đây là điểm cần ghi nhận khi test source, script không tự chế hash để che sai khác.
Khi tắt `useIfMatch`, script giữ nguyên If-Match nhập thủ công; xóa header đó nếu muốn
chạy bài không dùng precondition. Với ca ETag sai/cũ, đặt `useIfMatch=false` rồi tự nhập header.

## Ca lỗi có chủ đích

Script mặc định kiểm tra happy path. Để một request clone kiểm tra lỗi:

```javascript
// Request > Scripts > Pre-request (sau collection pre-request)
pm.variables.set("negativeCase", "true");
// Ví dụ kiểm tra thiếu token:
pm.request.headers.remove("Authorization");
```

Sau đó tự viết assertion HTTP/body mong đợi ở request Post-response.
Collection post-response sẽ bỏ qua assertion thành công và không ghi đè ID/task/ETag.
Vẫn cần có token environment để collection pre-request chạy trước; script request sẽ xóa
header sau đó. Với kiểm tra JSON/URL sai có chủ đích, dùng giá trị sai cụ thể thay vì biến chưa điền.
A02 có script riêng: khi clone để test lỗi, thay A02 post-response bằng assertion lỗi tương ứng.

Các ID đã xóa được giữ lại để test GET-after-DELETE. Với app khác, dùng environment riêng;
không tái sử dụng serviceId/subscriptionId/ETag của app trước.

## Nguồn API scripting

- [Postman request headers](https://learning.postman.com/docs/tests-and-scripts/write-scripts/postman-sandbox-reference/pm-request)
- [Variables và scope](https://learning.postman.com/docs/tests-and-scripts/write-scripts/postman-sandbox-reference/pm-variables/)
