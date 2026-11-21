# Chuyển Postman từ lab cũ sang MEP clean local

Đối chiếu ngày 18/10/2026: route Mp1, Mm5, MEPAuth, DNS và hai healthcheck giống source lab cũ. **Giữ 56 request, method, path, body và tên ID A01/P02/M01…**. Thay environment và thiết lập HTTPS; không cần viết lại thuật toán ký.

Bản checklist đã cập nhật: [API-TEST-CHECKLIST.md](API-TEST-CHECKLIST.md).
Bộ script đã copy vào [postman/](postman/README.md), không chứa credential thật.

## 1. Import environment mới, giữ nguyên collection

Import [mep-local.postman_environment.json](postman/mep-local.postman_environment.json), sau đó chọn environment `MEP clean local HTTPS`.
File để trống credential/token/ID tài nguyên. Không chứa secret bootstrap của máy.

| Biến | Lab cũ | Stack clean |
|---|---|---|
| gateway | http://127.0.0.1:8000 | **https://127.0.0.1:28443** |
| mep | http://127.0.0.1:18088 | http://127.0.0.1:28088 |
| auth | http://127.0.0.1:18090 | http://127.0.0.1:28090 |
| dns | http://127.0.0.1:18080 | http://127.0.0.1:28080 |
| edge | http://127.0.0.1:32759 | http://127.0.0.1:33759 |
| center | http://127.0.0.1:32757 | http://127.0.0.1:33757 |

Chỉ gateway dùng HTTPS trong cấu hình mới. Đừng đổi tất cả URL direct sang HTTPS.
Kong Admin ở `http://127.0.0.1:28001`, không phải nơi gửi Mp1. DNS query UDP chuyển từ 8053 sang **28053** trên host.

Các giá trị trên theo `.env.example`. Nếu đã tự đổi port trong `.env`, dùng giá trị hiện tại tương ứng.
Nếu URL collection đã là `{{gateway}}/...`, chỉ đổi environment. Nếu URL/header/body còn hardcode host cũ, thay bằng biến hoặc giá trị mới. Không đổi hostname/cổng nội bộ như `http://dns-server:8080/health` trong body service B2: đó là upstream mà container gọi.

Ví dụ giữ nguyên path:

```text
A02 POST {{gateway}}/mep/token
P09 GET  {{gateway}}/mep/mec_service_mgmt/v1/transports
P02 POST {{gateway}}/mep/mec_service_mgmt/v1/applications/{{appId}}/services
M01 POST {{mep}}/mepcfg/app_lcm/v1/applications/{{appId}}/appd_configuration
A04 GET  {{auth}}/mep/appMng/v1/applications/{{appId}}/confs
D01 GET  {{dns}}/health
```

Không thêm prefix `/mepserver` hoặc `/mepauth` từ ví dụ tài liệu EG-LDVS cũ.

## 2. Dùng credential của stack mới

Mở file **mep-local/secrets/bootstrap.json trong repo clean**, ánh xạ:

| JSON bootstrap | Biến Postman |
|---|---|
| app_id | appId |
| ak | ak |
| sk | sk |

Không lấy từ `Downloads/mep-master/local/full/secrets` của lab trước. Không đưa root_key, password database hoặc private key vào header Postman.

App bootstrap đã được provision lúc MEPAuth khởi động: có thể chạy A02 ngay, **không cần A03**.
Để test CRUD credential/termination, dùng environment thứ hai và app test riêng, tránh A05/M08 xóa app bootstrap.
Script A03 tùy chọn tạo bộ appId/ak/sk mới nếu cả ba biến đều trống; nếu đã điền credential bootstrap thì script giữ nguyên và A03 sẽ cập nhật chính app đó.

Không tái sử dụng state lấy từ DB cũ:

```text
token, serviceId, serviceSubscriptionId, terminationSubscriptionId,
taskId, taskResult, taskPhase, taskDetails, taskDone, capabilityId,
dnsEtag, trafficEtag, serviceEndpoint, serviceGatewayUrl
```

Environment mẫu đã để các biến này trống. `dnsRuleId` và `trafficRuleId` có thể giữ tên test cũ vì chúng là ID trong body tạo rule, nhưng vẫn phải chạy M01/poll M05 trên stack mới để rule thực sự tồn tại.
Tránh biến cùng tên trong collection/local/iteration data làm che giá trị environment.

## 3. Tin cậy certificate HTTPS

Với Postman desktop, vào **Settings → Certificates → CA Certificates**, bật tùy chọn CA và chọn:

```text
/home/msi/Documents/mec/edge_gallery/mep-master/mep-local/secrets/gateway.crt
```

File `.crt` này đã chứa certificate dạng PEM. Đây là CA/custom trust cho server, **không phải Client Certificate**. Không cần import `gateway.key` hoặc JWT private key. Giữ SSL certificate verification bật.
Nếu dùng Postman web để gọi localhost, cần agent có thể truy cập localhost trên máy đang chạy Docker, chẳng hạn Desktop Agent; chạy Postman desktop trực tiếp tránh nhầm máy thực hiện request.

Nguồn thao tác certificate: [Postman — CA and client certificates](https://learning.postman.com/docs/use/send-requests/authorization/certificates).

Kiểm tra TLS độc lập với Postman:

```bash
cd /home/msi/Documents/mec/edge_gallery/mep-master
curl --noproxy '*' --cacert mep-local/secrets/gateway.crt -i \
  https://127.0.0.1:28443/mep/mec_service_mgmt/v1/transports
```

HTTP 401 là đúng vì chưa có JWT. Lỗi certificate xảy ra trước kiểm tra JWT.

Nếu muốn chẩn đoán đường HTTP, đổi `gateway` sang `http://127.0.0.1:28000` rồi lấy token mới bằng A02. Dùng cùng gateway/hostname nhất quán cho token và API; không giữ header Host của HTTPS khi đã đổi URL.

## 4. Các script có cần sửa không?

**Không cần đổi thuật toán hoặc logic chỉ để chuyển stack.** Các script trong thư mục postman là bản dùng lại từ lab trước. Chúng dùng environment, không hardcode port cũ.

| Vị trí Postman | Script | Cần làm |
|---|---|---|
| Collection → Pre-request | [collection-pre-request.js](postman/collection-pre-request.js) | Giữ nguyên hoặc dán bản trong repo mới |
| Collection → Post-response | [collection-post-response.js](postman/collection-post-response.js) | Giữ nguyên; lưu ID vào environment mới |
| A02 → Pre-request | [A02-pre-request.js](postman/A02-pre-request.js) | Giữ nguyên; tự tính Host/date/signature từ URL và AK/SK mới |
| A02 → Post-response | [A02-post-response.js](postman/A02-post-response.js) | Giữ nguyên; lưu JWT mới vào token |
| A03 → Pre-request, tùy chọn | [A03-new-test-app-pre-request.js](postman/A03-new-test-app-pre-request.js) | Chỉ dùng khi tạo app test riêng; không xoay bootstrap tự động |

Collection/request dùng **No Auth** hoặc inherit từ collection No Auth vì script đặt Authorization. Tên request vẫn bắt đầu bằng ID checklist, ví dụ `P02 - Register service`.

A02 vẫn là POST, Body = none. Script tự đặt:

```text
Host: 127.0.0.1:28443
x-sdk-date: <UTC mới>
Authorization: SDK-HMAC-SHA256 Access=..., SignedHeaders=content-type;host;x-sdk-date, Signature=...
```

Chữ ký canonical path vẫn `/mep/token/`, còn URL gửi vẫn `/mep/token`. HTTPS không làm đổi cách HMAC; Host có port mới khiến kết quả signature mới khác trước. Không tạo header Signature riêng.
Xóa header ký thủ công trùng lặp hoặc Auth helper cũ có thể ghi đè header script.

Script response chọn `serviceGatewayUrl` từ URI gateway trả về và ghép với biến gateway hiện tại, nên route test động cũng chuyển sang HTTPS 28443.
Với request gọi route động tự tạo ngoài danh sách ID, đặt Bearer `{{token}}` thủ công như hướng dẫn script.

## 5. Khác biệt khi đánh giá kết quả

- **P30 callback:** stack mới đã có trust.cer và notification handler. Vướng mắc thiếu CA của lab trước đã được xử lý. Bạn vẫn cần receiver nhận POST mà container truy cập được; localhost của container không phải máy host. Bài callback direct đã pass trước đây, không đồng nghĩa toàn bộ notification/termination qua gateway đã test.
- **E01 edge/health:** khi LCM thiếu, source có thể ghi HTTP 500 trước khi thử MEP. Script happy-path mặc định kỳ vọng 200 nên có thể fail đúng với giới hạn này; không sửa thành luôn-pass. Muốn lưu ca kiểm tra “thiếu LCM”, clone E01, đặt `negativeCase=true` trong pre-request cấp request rồi tự assert 500 và kiểm tra nội dung/log.
- **C02:** vẫn cần Inventory thật, tenant và MECM access_token. Token A02 không thay cho MECM token. C01 healthy chỉ chứng minh process center chạy.
- **P21/P24/P22/P25:** giữ `useIfMatch=false` ban đầu. GET không luôn trả ETag; traffic PUT có sai khác cách tạo/so sánh ETag trong source. Không tái dùng ETag của DB cũ.
- **M05:** chỉ tiếp tục bài phụ thuộc AppD khi taskResult=SUCCESS, không chỉ HTTP 200 hoặc PROCESSING.
- **Discovery:** bootstrap có thể chưa có requiredServices. Nếu danh sách rỗng, dùng app test A03 với requiredServices theo B1, không mặc định kết luận route hỏng.

## 6. Thứ tự thử sau khi chuyển environment

1. A01/P01/D01/E02/C01: kiểm tra base URL mới.
2. A02 → P09: kiểm tra certificate, chữ ký, JWT và gateway.
3. Tạo app test riêng bằng A03 → A04 → A02 nếu cần CRUD/lifecycle đầy đủ.
4. P02 → P04 → P05 → P10/P11; nhận serviceId mới. M06 → M07 cho capability của service này.
5. P12/P16 tạo subscription với receiver thật, lưu hai ID riêng.
6. M01 → M05 đến SUCCESS → M02 → DNS/traffic rule APIs.
7. DNS D02/D03/D04; nếu dùng dig trên host, cổng là 28053.
8. Các bài xóa/termination chạy cuối, chỉ trên app test. P29 cần workflow termination đang chờ, không gọi độc lập rồi kỳ vọng 204.

Mapping toàn bộ 56 request, body và cleanup: [API-TEST-CHECKLIST.md](API-TEST-CHECKLIST.md).
Mapping chi tiết từng script/biến: [postman/README.md](postman/README.md).

## 7. Đã kiểm tra trong lần chuẩn bị này

- So sánh 8 file route/constants giữa hai repo: giống nhau.
- Bộ script chuyển sang repo clean, không nhúng secret thật.
- Chạy offline harness và đối chiếu chữ ký A02 với HMAC Python ở URL HTTPS mới.
- Không tự gửi collection Postman, không chạy lại 56 API và không thay đổi container đang chạy.
