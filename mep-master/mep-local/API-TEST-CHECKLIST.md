# Danh sách API để test bằng Postman

Đối chiếu lại route source clean ngày 18/10/2026 (method/path giống lab cũ): **56 cặp method/URL** do code ứng dụng của repo khai báo. Đây là inventory và kế hoạch test, **không phải kết quả đã chạy đủ 56 request**. Kết quả smoke trước đó nằm trong [VALIDATION.md](VALIDATION.md).

Phạm vi gồm MEPServer (Mp1, Mm5), MEPAuth, DNS, healthcheck và healthcheck-m. Kong Admin, API Elasticsearch/PostgreSQL, API framework/vendor ServiceComb và API LCM/Inventory bên ngoài không tính vào 56 request này. Plugin Kong `appid-header` không khai báo API riêng; kiểm tra bằng request Mp1 qua gateway. Proxy Mm5 chỉ chuyển tiếp request, không thêm API nghiệp vụ.

Chuyển collection từ lab cũ: [POSTMAN-MIGRATION.md](POSTMAN-MIGRATION.md).

Bộ script dùng chung và hướng dẫn gắn vào Postman: [postman/README.md](postman/README.md).
Script tự gắn header, lưu service/subscription/task ID, cập nhật trạng thái AppD,
thu thập ETag khi có và tạo timestamp http-log. A02 vẫn dùng script ký riêng.

## 1. Environment và quy ước Postman

| Biến | Giá trị local mặc định |
|---|---|
| `gateway` | `https://127.0.0.1:28443` |
| `mep` | `http://127.0.0.1:28088` |
| `auth` | `http://127.0.0.1:28090` |
| `dns` | `http://127.0.0.1:28080` |
| `edge` | `http://127.0.0.1:33759` |
| `center` | `http://127.0.0.1:33757` |
| `appId` | UUID ứng dụng test riêng, ví dụ `d97504b6-2214-4a29-9b25-98f1e36c042f` |
| `ak`, `sk` | AK 20 ký tự, SK 64 ký tự của chính ứng dụng test |
| `token` | `access_token` trả về từ A02 |
| `serviceId` | `serInstanceId` trả về từ P02; giữ nguyên toàn bộ chuỗi |
| `serviceSubscriptionId` | ID trả về từ P12 hoặc đoạn cuối header `Location` |
| `terminationSubscriptionId` | ID trả về từ P16 hoặc đoạn cuối header `Location` |
| `dnsRuleId` | `postman-dns-01` |
| `trafficRuleId` | `postman-traffic-01` |
| `taskId` | `taskId` trả về từ thao tác AppD gần nhất |
| `capabilityId` | ID lấy từ danh sách M06; không tự đoán |
| `callbackUrl` | URL receiver mà container mepserver truy cập được |
| `edgePeerIp` | IP edge thực sự truy cập được từ container healthcheck |
| `tenantId`, `mecmToken` | Chỉ cần cho C02; lấy từ MECM thật |

Các port trên theo Compose mặc định; nếu đổi `.env`, cập nhật tương ứng.

Quy ước header trong bảng:

- **J**: `Authorization: Bearer {{token}}`. Gọi Mp1 qua `gateway` để kiểm tra cả JWT và plugin Kong. Token phải thuộc `appId` trên URL. Không tự gán `X-AppInstanceId` để thay danh tính qua gateway.
- **D**: Gọi trực tiếp `mep`; đặt `X-AppInstanceId: {{appId}}` cho request có appId. Đây là kiểm tra backend local, không chứng minh gateway authorization.
- **A**: Gọi trực tiếp `auth`, đặt `X-Real-Ip: 127.0.0.1` (controller kiểm tra header này).
- Mọi body JSON dùng **Body → raw → JSON** và `Content-Type: application/json`.
- Request không có body để Body = none. Không áp dụng Bearer auth ở cấp collection cho health, DNS, MEPAuth configuration hoặc token-signing.
- HTTP status dưới đây là nhánh thành công dự kiến theo source, chỉ đúng khi đủ điều kiện. Với AppD còn phải kiểm tra kết quả task; HTTP 200 chưa chứng minh thao tác nền thành công.

## 2. MEPAuth — 5 request

| ID | Method | URL | Header / body | Kiểm tra |
|---|---|---|---|---|
| A01 | GET | `{{auth}}/health` | Không | 200 |
| A02 | POST | `{{gateway}}/mep/token` | SDK-HMAC-SHA256; body rỗng, xem phần 8 | 200; lưu access_token, token_type, expires_in |
| A03 | PUT | `{{auth}}/mep/appMng/v1/applications/{{appId}}/confs` | A; B1 | 200; tạo/cập nhật credential ứng dụng test |
| A04 | GET | `{{auth}}/mep/appMng/v1/applications/{{appId}}/confs` | A | 200; đúng app, AK và required_services; SK lưu mã hóa |
| A05 | DELETE | `{{auth}}/mep/appMng/v1/applications/{{appId}}/confs` | A | 200; xóa credential, chạy cuối |

Chạy A03 trước A02 khi dùng ứng dụng test mới. Không dùng app bootstrap cho các bài xóa/termination. Nếu dùng credential bootstrap cho bài chỉ đọc, lấy từ file local `secrets/bootstrap.json`; không chép secret thật vào tài liệu/export dùng chung.

## 3. Mp1 — 30 request

Các đường dẫn ghi đầy đủ để sao chép vào Postman. B2…B7 là mẫu ở phần 7.

| ID | Method | URL | Header / body | Kiểm tra / điều kiện |
|---|---|---|---|---|
| P01 | GET | `{{mep}}/health` | Không | 200 |
| P02 | POST | `{{gateway}}/mep/mec_service_mgmt/v1/applications/{{appId}}/services` | J; B2 | 201; lưu serInstanceId và endpoint được cấp |
| P03 | GET | `{{gateway}}/mep/mec_service_mgmt/v1/applications/{{appId}}/services` | J | 200; discovery; cần quyền requiredServices |
| P04 | GET | `{{gateway}}/mep/mec_service_mgmt/v1/applications/{{appId}}/services/{{serviceId}}` | J | 200; service đã tạo |
| P05 | PUT | `{{gateway}}/mep/mec_service_mgmt/v1/applications/{{appId}}/services/{{serviceId}}` | J; B2 sửa version | 200; GET lại xác nhận |
| P06 | DELETE | `{{gateway}}/mep/mec_service_mgmt/v1/applications/{{appId}}/services/{{serviceId}}` | J | 204; chạy sau bài service/heartbeat |
| P07 | GET | `{{gateway}}/mep/mec_service_mgmt/v1/services` | J | 200; discovery toàn cục, vẫn chịu quyền ứng dụng |
| P08 | GET | `{{gateway}}/mep/mec_service_mgmt/v1/services/{{serviceId}}` | J | 200; service tồn tại |
| P09 | GET | `{{gateway}}/mep/mec_service_mgmt/v1/transports` | J | 200; danh sách transport |
| P10 | GET | `{{gateway}}/mep/mec_service_mgmt/v1/applications/{{appId}}/services/{{serviceId}}/liveness` | J | 200; service có livenessInterval > 0 |
| P11 | PUT | `{{gateway}}/mep/mec_service_mgmt/v1/applications/{{appId}}/services/{{serviceId}}/liveness` | J; `{"state":"ACTIVE"}` | 204; đọc lại timestamp |
| P12 | POST | `{{gateway}}/mep/mec_service_mgmt/v1/applications/{{appId}}/subscriptions` | J; B3 | 201; lưu ID subscription dịch vụ |
| P13 | GET | `{{gateway}}/mep/mec_service_mgmt/v1/applications/{{appId}}/subscriptions` | J | 200 |
| P14 | GET | `{{gateway}}/mep/mec_service_mgmt/v1/applications/{{appId}}/subscriptions/{{serviceSubscriptionId}}` | J | 200 |
| P15 | DELETE | `{{gateway}}/mep/mec_service_mgmt/v1/applications/{{appId}}/subscriptions/{{serviceSubscriptionId}}` | J | 204 |
| P16 | POST | `{{gateway}}/mep/mec_app_support/v1/applications/{{appId}}/subscriptions` | J; B4 | 201; lưu ID subscription termination riêng |
| P17 | GET | `{{gateway}}/mep/mec_app_support/v1/applications/{{appId}}/subscriptions` | J | 200 |
| P18 | GET | `{{gateway}}/mep/mec_app_support/v1/applications/{{appId}}/subscriptions/{{terminationSubscriptionId}}` | J | 200 |
| P19 | DELETE | `{{gateway}}/mep/mec_app_support/v1/applications/{{appId}}/subscriptions/{{terminationSubscriptionId}}` | J | 204; giữ lại nếu đang test termination notification |
| P20 | GET | `{{gateway}}/mep/mec_app_support/v1/applications/{{appId}}/dns_rules` | J | 200; tạo AppD bằng M01 trước |
| P21 | GET | `{{gateway}}/mep/mec_app_support/v1/applications/{{appId}}/dns_rules/{{dnsRuleId}}` | J | 200; lưu ETag nếu response có |
| P22 | PUT | `{{gateway}}/mep/mec_app_support/v1/applications/{{appId}}/dns_rules/{{dnsRuleId}}` | J; B6 | 200; If-Match tùy chọn, dùng ETag mới nhất |
| P23 | GET | `{{gateway}}/mep/mec_app_support/v1/applications/{{appId}}/traffic_rules` | J | 200; tạo AppD trước |
| P24 | GET | `{{gateway}}/mep/mec_app_support/v1/applications/{{appId}}/traffic_rules/{{trafficRuleId}}` | J | 200; lưu ETag nếu response có |
| P25 | PUT | `{{gateway}}/mep/mec_app_support/v1/applications/{{appId}}/traffic_rules/{{trafficRuleId}}` | J; B7 | 200; If-Match tùy chọn; GET lại |
| P26 | GET | `{{gateway}}/mep/mec_app_support/v1/timing/current_time` | J | 200; timestamp, trạng thái đồng bộ NTP |
| P27 | GET | `{{gateway}}/mep/mec_app_support/v1/timing/timing_caps` | J | 200; khả năng timing |
| P28 | POST | `{{gateway}}/mep/mec_app_support/v1/applications/{{appId}}/confirm_ready` | J; `{"indication":"READY"}` | 204 |
| P29 | POST | `{{gateway}}/mep/mec_app_support/v1/applications/{{appId}}/confirm_termination` | J; `{"operationAction":"TERMINATING"}` | 204 chỉ khi có termination đang chờ và operationAction khớp |
| P30 | POST | `{{gateway}}/mep/mec_app_support/v1/applications/{{appId}}/callback` | J; header `callbackReference: {{callbackUrl}}`; body `{"message":"postman-test"}` | 204; receiver nhận POST; xem phần 10 |

Discovery nên test không filter và có filter. Source đọc `ser_name`, `instance_id`, `version`, `env` ở nhánh discovery theo ứng dụng; nhánh tìm theo thuộc tính còn đọc `ser_category_id`, `scope_of_locality`, `consumed_local_only`, `is_local`. Kiểm tra kết quả thực tế, không mặc định các filter kết hợp theo AND: `FindInstanceByKey` đang dùng các điều kiện OR. Ví dụ: `?ser_name=postmanService` và `?scope_of_locality=MEC_HOST`.

## 4. Mm5/configuration/governance — 12 request

| ID | Method | URL | Header / body | Kiểm tra / điều kiện |
|---|---|---|---|---|
| M01 | POST | `{{mep}}/mepcfg/app_lcm/v1/applications/{{appId}}/appd_configuration` | D; B5 | 200; lưu taskId, poll M05 |
| M02 | GET | `{{mep}}/mepcfg/app_lcm/v1/applications/{{appId}}/appd_configuration` | D | 200; config đã hoàn tất |
| M03 | PUT | `{{mep}}/mepcfg/app_lcm/v1/applications/{{appId}}/appd_configuration` | D; B5 sửa TTL/priority | 200; poll task mới; GET lại |
| M04 | DELETE | `{{mep}}/mepcfg/app_lcm/v1/applications/{{appId}}/appd_configuration` | D | 200; poll task xóa; chạy sau DNS/traffic |
| M05 | GET | `{{mep}}/mepcfg/app_lcm/v1/tasks/{{taskId}}/appd_configuration` | D | 200; kiểm tra configResult/configPhase/Detailed đến trạng thái kết thúc |
| M06 | GET | `{{mep}}/mepcfg/mec_platform_config/v1/capabilities` | D | 200; cần service đã đăng ký để có dữ liệu |
| M07 | GET | `{{mep}}/mepcfg/mec_platform_config/v1/capabilities/{{capabilityId}}` | D | 200; ID lấy từ M06 |
| M08 | DELETE | `{{mep}}/mep/mec_app_support/v1/applications/{{appId}}/AppInstanceTermination` | D | 200 khi workflow hoàn tất; xóa AppD, service và auth của app |
| M09 | POST | `{{mep}}/mep/service_govern/v1/kong_log` | D; B9 | 200; kiểm tra log được index trong Elasticsearch |
| M10 | GET | `{{mep}}/mep/service_govern/v1/kong_log` | D | 200; thống kê gọi API, không phải danh sách raw log |
| M11 | GET | `{{mep}}/mep/service_govern/v1/subscribe_statistic` | D | 200; thống kê subscription |
| M12 | GET | `{{mep}}/mep/service_govern/v1/services` | D | 200; dữ liệu service governance |

M08 có route thuộc prefix Mp1 nên cũng có thể gọi qua gateway với J. Chú ý chữ hoa **AppInstanceTermination**. Đây là workflow khác M04, không dùng thay thế nhau. Khi kiểm tra đầy đủ M08 + P29: giữ subscription termination, chuẩn bị receiver, gửi M08 và trong lúc server chờ gửi P29 từ request khác sau khi nhận notification. Không đợi M08 hoàn tất rồi mới confirm. Nên dùng một app test thứ hai cho workflow này để không phá dữ liệu các bài còn lại.

## 5. DNS server — 4 request

| ID | Method | URL | Body | Kiểm tra |
|---|---|---|---|---|
| D01 | GET | `{{dns}}/health` | Không | 200 |
| D02 | POST | `{{dns}}/mep/dns_server_mgmt/v1/rrecord` | B8 | 200; thêm record |
| D03 | PUT | `{{dns}}/mep/dns_server_mgmt/v1/rrecord/postman-direct.test./A` | B8 đổi rData | 200; name/type phải khớp URL |
| D04 | DELETE | `{{dns}}/mep/dns_server_mgmt/v1/rrecord/postman-direct.test./A` | Không | 200; xóa record |

Có query `zone` tùy chọn, mặc định `.`; dùng cùng zone suốt vòng đời record. Không có HTTP GET đọc/liệt kê record. Lặp vòng đời với AAAA và IPv6. Giữ dấu chấm cuối FQDN. Dùng domain khác AppD để hai bài không đè dữ liệu nhau.

Kiểm tra phân giải thật sau POST/PUT và sau DELETE (DNS dùng UDP, không phải HTTP Postman):

```bash
dig @127.0.0.1 -p 28053 postman-direct.test. A
```

## 6. Healthcheck — 5 request

| ID | Method | URL | Header / body | Kiểm tra / điều kiện |
|---|---|---|---|---|
| E01 | GET | `{{edge}}/health-check/v1/edge/health` | Không | Thiếu LCM có thể 500 dù MEP healthy do ghi response sớm; xem phần 10 |
| E02 | GET | `{{edge}}/health-check/v1/edge/action/start` | Không | 200; process liveness |
| E03 | POST | `{{edge}}/health-check/v1/edge/action/start` | `{"mechostIp":["{{edgePeerIp}}"]}` | Kiểm tra trạng thái từng peer; peer phải nghe port 32759 |
| C01 | GET | `{{center}}/health-check/v1/center/health` | Không | 200; process liveness |
| C02 | GET | `{{center}}/health-check/v1/center/tenants/{{tenantId}}/action/start` | `access_token: {{mecmToken}}` | Cần Inventory thật và MEC host; chưa thể có bài thành công end-to-end chỉ với repo |

E03: `127.0.0.1` nhìn từ container là chính container đó. Source đánh dấu IP trùng `LOCAL_IP` là true mà không gọi lại health endpoint; vì vậy self-result không chứng minh probe liên node. E01 thực tế có thể trả 500 khi thiếu LCM dù MEP probe thành công. C02 dùng access_token MECM, không thay bằng MEP JWT.

## 7. Body mẫu

### B1 — credential ứng dụng test

Tự tạo `ak`/`sk` đúng độ dài trong environment trước khi gửi. Không xoay AK/SK giữa chừng nếu còn dùng token/session của bài cũ.

```json
{
  "authInfo": {"credentials": {"accessKeyId": "{{ak}}", "secretKey": "{{sk}}"}},
  "appInfo": {"appName": "postman-app", "requiredServices": ["service-discovery"]}
}
```

`service-discovery` được source dùng để cho phép discovery mọi service. Nếu muốn test giới hạn quyền, đổi thành danh sách tên service cụ thể rồi kiểm tra lại kết quả.

### B2 — đăng ký/cập nhật service

```json
{
  "serName": "postmanService",
  "version": "1.0.0",
  "state": "ACTIVE",
  "serializer": "JSON",
  "livenessInterval": 300,
  "transportInfo": {
    "type": "REST_HTTP", "protocol": "HTTP", "version": "1.1",
    "endpoint": {"uris": ["http://dns-server:8080/health"]}
  }
}
```

DNS health được dùng làm upstream thật sẵn có trong Compose. Sau đăng ký, gọi endpoint gateway trong response để kiểm tra chuyển tiếp; thay hostname gateway nội bộ bằng `127.0.0.1:28443`, giữ nguyên path và gửi Bearer token. Đây là route động, không cộng thêm vào 56 route tĩnh. Với P05 có thể lấy object P04 làm body rồi sửa version để giữ đủ thuộc tính. Gửi heartbeat trong interval khi làm bài dài.

### B3 — subscription dịch vụ

```json
{
  "subscriptionType": "SerAvailabilityNotificationSubscription",
  "callbackReference": "{{callbackUrl}}",
  "_links": {"self": {"href": "{{callbackUrl}}"}},
  "filteringCriteria": {"serNames": ["postmanService"], "states": ["ACTIVE", "INACTIVE"]}
}
```

### B4 — subscription termination

```json
{
  "subscriptionType": "AppTerminationNotificationSubscription",
  "callbackReference": "{{callbackUrl}}",
  "_links": {"self": {"href": "{{callbackUrl}}"}},
  "appInstanceId": "{{appId}}"
}
```

### B5 — AppD tạo sẵn DNS và traffic rule

```json
{
  "appName": "postman-app",
  "appSupportMp1": true,
  "appDNSRule": [{
    "dnsRuleId": "{{dnsRuleId}}", "domainName": "postman-appd.test.",
    "ipAddressType": "IP_V4", "ipAddress": "192.0.2.10", "ttl": 30, "state": "ACTIVE"
  }],
  "appTrafficRule": [{
    "trafficRuleId": "{{trafficRuleId}}", "filterType": "FLOW", "priority": 10,
    "trafficFilter": [{"srcAddress": ["192.0.2.0/24"], "dstAddress": ["198.51.100.10/32"], "protocol": ["TCP"], "dstPort": ["8080"]}],
    "action": "PASSTHROUGH", "state": "ACTIVE"
  }]
}
```

### B6 — cập nhật DNS rule Mp1

```json
{
  "dnsRuleId": "{{dnsRuleId}}", "domainName": "postman-appd.test.",
  "ipAddressType": "IP_V4", "ipAddress": "192.0.2.10", "ttl": 30, "state": "INACTIVE"
}
```

Test ACTIVE → INACTIVE → ACTIVE, GET lại và dùng dig kiểm tra tác động. Các thuộc tính được phép thay đổi phụ thuộc controller; dùng đổi state làm ca cơ bản, dùng Mm5 AppD PUT để test thay cấu hình đầy đủ.

### B7 — cập nhật traffic rule Mp1

```json
{
  "trafficRuleId": "{{trafficRuleId}}", "filterType": "FLOW", "priority": 20,
  "trafficFilter": [{"srcAddress": ["192.0.2.0/24"], "dstAddress": ["198.51.100.10/32"], "protocol": ["TCP"], "dstPort": ["8080"]}],
  "action": "PASSTHROUGH", "state": "INACTIVE"
}
```

### B8 — DNS management trực tiếp

```json
{"name":"postman-direct.test.","type":"A","class":"IN","ttl":30,"rData":["192.0.2.20"]}
```

PUT đổi IP thành `192.0.2.21`. Bài AAAA đổi cả type trên URL/body thành `AAAA` và rData thành `["2001:db8::20"]`.

### B9 — bản ghi http-log tổng hợp

```json
{
  "request": {
    "method": "GET", "uri": "/mep/mec_service_mgmt/v1/services",
    "url": "https://127.0.0.1:28443/mep/mec_service_mgmt/v1/services",
    "headers": {"host": "127.0.0.1:28443", "content-type": "application/json"},
    "querystring": {}
  },
  "response": {"status": 200},
  "service": {"name": "mepserver"},
  "upstream_uri": "/mep/mec_service_mgmt/v1/services",
  "started_at": {{startedAtMs}}
}
```

Đặt `startedAtMs` thành Unix epoch milliseconds hiện tại trước khi gửi. Mẫu này không chứa JWT nên không kiểm tra gán appInstanceId từ token. Bài tích hợp thật: gọi API qua Kong, chờ plugin http-log chuyển log, rồi kiểm tra M10/Elasticsearch. GET M10 chỉ là thống kê nên có thể không thấy một document riêng ngay lập tức.

## 8. Ký request token để đưa vào Postman

Script có sẵn để sao chép: [A02-pre-request.js](postman/A02-pre-request.js)
vào **Scripts → Pre-request**, và [A02-post-response.js](postman/A02-post-response.js)
vào **Scripts → Post-response** để lưu JWT vào biến `token`.
Chọn environment có `gateway`, `ak`, `sk`; URL `{{gateway}}/mep/token`,
Auth = No Auth, Body = none. Pre-request tự đặt cả bốn header bên dưới,
không cần tạo header `Signature` riêng. Signature được tính mới mỗi lần Send,
không có sẵn trong bootstrap.json. Script dùng Web Crypto của Postman hiện tại.

A02 không phải OAuth2 client_credentials thông thường. Dùng thuật toán đã chạy thành công ở [smoke.py](smoke.py), không dùng Basic Auth và không gửi JSON `{}` thay body rỗng.

Thiết lập A02: POST `{{gateway}}/mep/token`, Auth = No Auth, Body = none. Các header:

```text
Content-Type: application/json
Host: 127.0.0.1:28443
x-sdk-date: <UTC dạng YYYYMMDDTHHmmssZ>
Authorization: SDK-HMAC-SHA256 Access=<ak>, SignedHeaders=content-type;host;x-sdk-date, Signature=<hex signature>
```

Khi tự viết pre-request script, áp dụng chính xác:

```text
signedHeaders = "content-type;host;x-sdk-date"
canonicalHeaders = "content-type:application/json\nhost:" + host + "\nx-sdk-date:" + date + "\n"
canonicalRequest = join("\n", ["POST", "/mep/token/", "", canonicalHeaders, signedHeaders, SHA256_HEX("")])
stringToSign = join("\n", ["SDK-HMAC-SHA256", date, SHA256_HEX(canonicalRequest)])
signature = HMAC_SHA256_HEX(key=sk, message=stringToSign)
```

`host` phải đúng host:port của URL (mặc định `127.0.0.1:28443`), chuỗi canonical path **có dấu `/` cuối**, URL thực vẫn `/mep/token`. Tạo date/signature mới mỗi lần gửi. Lấy token và gọi API qua cùng gateway để giữ client IP nhất quán. Lưu `access_token` vào environment variable `token` sau response A02. Secret chỉ lưu local/private.

## 9. Thứ tự test và các biến thể cần có

1. Health: A01, P01, D01, E02, C01; sau đó E01/E03 theo điều kiện mạng.
2. A03 → A04 → A02 → P09; kiểm tra P09 thiếu/sai token bị từ chối qua Kong.
3. P12 → P13 → P14; tạo subscription trước thay đổi service nếu muốn quan sát notification.
4. P02 → P03/P04/P07/P08 → P05 → P10/P11; gọi thêm route gateway động. Đọc M06/M07/M10/M11/M12 khi còn dữ liệu.
5. M01 → poll M05 → M02 → P20/P21/P22 và P23/P24/P25 → M03 → poll M05 → đọc lại.
6. P26/P27/P28, P16/P17/P18; P30 khi đủ receiver và CA. M09 → M10 sau khi Elasticsearch refresh.
7. D02 → dig → D03 → dig → D04 → dig; lặp AAAA.
8. Cleanup vòng CRUD: P15/P19 → P06 → M04 → poll M05 → A05. Kiểm tra GET tài nguyên đã xóa trả lỗi phù hợp, không còn dữ liệu cũ.
9. Vòng termination riêng trên app test khác: provision auth/AppD/service/subscription → M08, nhận notification → P29 trong lúc M08 đang chạy → xác minh service/AppD/auth được dọn. Không cleanup bằng CRUD trước bài này.
10. C02: ghi **blocked do Inventory/MECM ngoài repo** nếu chưa có dependency; không đánh dấu pass dựa trên C01.

Mỗi request cần ít nhất ca thành công (nếu đủ điều kiện), sau đó chọn các ca lỗi tương ứng:

| Loại | Các biến thể cần kiểm tra |
|---|---|
| Authentication | Thiếu JWT, JWT sai/hết hạn, token app khác appId; chữ ký AK/SK sai, date cũ, body/host thay đổi sau khi ký |
| Validation | JSON lỗi, thiếu trường bắt buộc, UUID sai, enum sai, ID URL và body không khớp |
| Resource lifecycle | Tạo trùng; đọc/sửa/xóa ID không tồn tại; GET sau DELETE; PUT rồi GET lại |
| Concurrency | AppD đang PROCESSING mà gửi thao tác mới; poll taskId không tồn tại |
| ETag | GET lấy ETag → PUT đổi dữ liệu với ETag đúng; PUT đổi dữ liệu với ETag cũ/sai; đọc lại để xác minh không ghi đè |
| Filtering | Có/không có kết quả; requiredServices giới hạn; filter matching/nonmatching; không mặc định OR là AND |
| Callback | Receiver nhận đúng body; timeout/receiver lỗi; không có callbackReference; cấu hình CA không hợp lệ |
| Dependency | Elasticsearch/DNS/NTP/Inventory không sẵn sàng trong bài lỗi có kiểm soát; phân biệt health process và dependency |

Không cố định tất cả ca lỗi là 400/404: Kong, Beego và MEP có mapping lỗi khác nhau. Ghi HTTP status, response body, tài nguyên trước/sau và log tương ứng. Nếu có 5xx với input sai, ghi lỗi implementation thay vì đánh dấu validation pass.

## 10. Giới hạn khi đánh giá kết quả local

- Stack mới đã mount trust certificate và đăng ký notification handler. P30 đã được kiểm tra trực tiếp với HTTP receiver tạm; vẫn cần receiver truy cập được từ container khi test bằng Postman. Chưa khẳng định toàn bộ notification/termination workflow đã pass.
- Postman là HTTP client; cần receiver riêng để nhận notification/callback. `localhost` trong container không phải host chạy Postman.
- P29 chỉ hợp lệ khi termination đang diễn ra; source enum có lỗi chính tả literal `STOPPPING`. Dùng `TERMINATING` khi workflow yêu cầu, không tự sửa thành `STOPPING` trong request và kỳ vọng được chấp nhận.
- Mp1 không có POST/DELETE dns_rules hoặc traffic_rules; tạo/xóa bằng AppD Mm5. Heartbeat dùng PUT, không PATCH. Cập nhật service dùng PUT URL có serviceId, không PUT collection.
- Dataplane `none` chỉ lưu/ghi log thao tác traffic: test API thành công không chứng minh packet được forward/drop trên UPF thật. DNS REST + dig là bài riêng có thể kiểm tra tác động thực tế.
- C02 có source nhưng thiếu Inventory. E01 dùng OR, tuy nhiên probe LCM ghi HTTP 500 trước khi thử MEP; thiếu LCM có thể vẫn 500 dù MEP probe thành công.
- 56 là độ phủ route tĩnh, không phải số test case cuối cùng. Các biến thể auth, lỗi, callback, query, lifecycle và route động làm số test case lớn hơn.

## 11. Nguồn đối chiếu

- [Mp1 routes](../mepserver/mp1/controller.go), [Mm5 routes](../mepserver/mm5/controller.go), [path constants](../mepserver/common/util/const.go).
- [MEPAuth routes](../mepauth/routers/doc.go), [health router](../mepauth/routers/router.go), [auth models](../mepauth/models/authinfo.go).
- [DNS routes/handlers](../dns-server/mgmt/controller.go).
- [Edge routes](../healthcheck/routers/router.go), [center routes](../healthcheck-m/routers/router.go).
- [Service/subscription models](../mepserver/common/models), [AppD rule models](../mepserver/common/extif/dataplane/dataplane_if.go).
- [Callback handler](../mepserver/mp1/plans/app_callback.go), [signature đã smoke-test](smoke.py).
