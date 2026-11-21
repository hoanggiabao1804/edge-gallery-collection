# Đăng ký MEC Hello App thủ công bằng Postman

## Điều kiện

1. Đã khởi chạy MEP stack theo `mep-master/mep-local/README.md`.
2. Đã khởi chạy app từ thư mục này:
   `docker --config ../mep-master/mep-local/.docker-cli compose up -d --build`.
3. Container app và MEP cùng nằm trên Docker network `mep-local_mep`. Kiểm tra app từ host:
   `GET http://127.0.0.1:18081/health`.

Import environment `mep-local/postman/MEP-clean-local.postman_environment.json` từ repo MEP. Import `mep-local/secrets/gateway.crt` vào Postman làm CA để gọi HTTPS gateway mà không tắt xác minh certificate. Nếu cần lab HTTP, có thể đặt `gateway=http://127.0.0.1:28000`; khi đó A02 phải ký đúng host:port này.

Trong Postman dùng các biến:

| Biến | Giá trị |
|---|---|
| `gateway` | `https://127.0.0.1:28443` (the imported MEP Postman environment already uses this) |
| `auth` | `http://127.0.0.1:28090` |
| `appId`, `ak`, `sk` | Tạo ở bước A03; giữ nguyên giữa các request |
| `token` | Lấy ở bước A02 |
| `serviceId` | Lấy từ response P02 |

Dùng environment riêng cho app Python; không tái sử dụng `appId`/AK/SK/token của `mep-agent-test`. Token cho P02/P03/P07 phải lấy bằng A02 từ chính Postman trên host vì Kong ràng buộc JWT với IP client.

Có thể tái sử dụng collection scripts trong `mep-master/mep-local/postman`. Nếu dùng chúng, đặt tên request có prefix `A03`, `A02`, `P02`, `P04`, `P06`; đặt collection Authorization là **No Auth**; cài `collection-pre-request.js` và `collection-post-response.js`. Gắn `A03-new-test-app-pre-request.js` vào riêng A03 trong một environment mới, trống `appId`/`ak`/`sk`. Gắn `A02-pre-request.js` và `A02-post-response.js` riêng vào A02.

## 1. Tạo danh tính app test (A03)

Đây là danh tính để MEPAuth nhận diện app, không phải thao tác deploy container. Dùng appId, AK, SK riêng; không dùng bootstrap app nếu định xóa credential sau bài test.

- Method: `PUT`
- URL: `{{auth}}/mep/appMng/v1/applications/{{appId}}/confs`
- Authorization: **No Auth**
- Headers: `Content-Type: application/json`, `X-Real-Ip: 127.0.0.1`
- Body → raw → JSON:

```json
{
  "authInfo": {
    "credentials": {
      "accessKeyId": "{{ak}}",
      "secretKey": "{{sk}}"
    }
  },
  "appInfo": {
    "appName": "mec-hello-app",
    "requiredServices": ["service-discovery"]
  }
}
```

Gửi request và xác nhận thành công (`200`). Nếu không dùng script sinh app test, tự tạo appId UUID, AK dài 20 ký tự và SK dài 64 ký tự; dùng đúng cùng bộ giá trị cho toàn bộ các bước.

## 2. Lấy JWT (A02)

- Method: `POST`
- URL: `{{gateway}}/mep/token`
- Authorization: **No Auth**
- Body: **none** (không gửi `{}`)
- Chạy A02 pre-request signing script. Script dùng AK/SK, tự tạo `x-sdk-date`, `Host` và chữ ký `SDK-HMAC-SHA256`.
- Xác nhận `200`; A02 post-response lưu `access_token` thành biến `token`.

Nếu ký lỗi, kiểm tra gateway đang chạy, `ak`/`sk` đúng với A03 và body để `none`.

## 3. Đăng ký service của app (P02)

Đây là bước đăng ký endpoint đang chạy để service discovery của MEP tìm thấy. MEP không khởi chạy app trong bước này.

- Method: `POST`
- URL: `{{gateway}}/mep/mec_service_mgmt/v1/applications/{{appId}}/services`
- Authorization: **No Auth** trong Postman; collection pre-request sẽ gắn `Authorization: Bearer {{token}}`.
- Headers: `Content-Type: application/json`
- Body → raw → JSON:

```json
{
  "serName": "mec-hello-app",
  "version": "1.0.0",
  "state": "ACTIVE",
  "serializer": "JSON",
  "livenessInterval": 0,
  "transportInfo": {
    "type": "REST_HTTP",
    "protocol": "HTTP",
    "version": "1.1",
    "endpoint": {
      "uris": ["http://mec-hello-app:8080/api/hello"]
    }
  }
}
```

Gửi request. Kết quả mong đợi là `201 Created`; lưu `serInstanceId` đầy đủ (hoặc `serviceId` do script trích xuất) thành biến `serviceId`. Host `mec-hello-app` là DNS alias nội bộ của Docker network; dùng chính hostname này trong URI đăng ký, không thay bằng `localhost`. `livenessInterval` đặt `0` vì app Python này chưa gửi heartbeat lên MEP.

## 4. Xác minh và khám phá service (P03/P04/P07)

- Method: `GET`
- URL: `{{gateway}}/mep/mec_service_mgmt/v1/applications/{{appId}}/services/{{serviceId}}`
- Authorization: **No Auth** trong Postman; collection script sẽ gắn Bearer token.
- Kỳ vọng: `200`, service có tên `mec-hello-app` và endpoint đã đăng ký.

Gửi thêm P03 `GET {{gateway}}/mep/mec_service_mgmt/v1/applications/{{appId}}/services` hoặc P07 `GET {{gateway}}/mep/mec_service_mgmt/v1/services`, dùng cùng token, để tìm `mec-hello-app` trong danh sách discovery.

## 5. Gọi app qua endpoint đã đăng ký

Nếu đã gắn collection post-response script, biến `serviceGatewayUrl` được lưu từ P02/P04. Tạo request `GET {{serviceGatewayUrl}}` và tự gắn `Authorization: Bearer {{token}}`; request mới không có ID checklist nên collection script không gắn header. Kỳ vọng JSON chứa `message: "Hello from a MEC app"`.

Response đăng ký có thể trả URI gateway nội bộ như `http://mep-api-gw.mep:8000/...`. Từ Postman chạy trên host, thay authority bằng `https://127.0.0.1:28443`, giữ nguyên path do MEP trả về. Gửi `GET` với `Authorization: Bearer {{token}}`. Nếu dùng gateway HTTP lab thì thay authority bằng `http://127.0.0.1:28000`. Nếu muốn kiểm tra app độc lập với MEP/Kong, gọi `GET http://127.0.0.1:18081/api/hello`.

Có thể thử `POST http://127.0.0.1:18081/api/echo` với body `{"test": "postman"}` để kiểm tra route echo trực tiếp. Service đã đăng ký trỏ đến `/api/hello`.

## 6. Dọn dẹp

Trước khi dừng container, gọi P06:

- Method: `DELETE`
- URL: `{{gateway}}/mep/mec_service_mgmt/v1/applications/{{appId}}/services/{{serviceId}}`
- Authorization: Bearer token (collection script tự gắn nếu request tên `P06 ...`).
- Kỳ vọng: `204 No Content`.

Nếu muốn xóa luôn credential test, chạy A05 sau P06. Sau đó trong `mec-apps/` chạy `docker --config ../mep-master/mep-local/.docker-cli compose down`. Xóa service registration không dừng container; hai thao tác này độc lập.

## Lỗi thường gặp

- `mec-hello-app` không resolve: app chưa attach được vào network MEP. Khởi chạy stack MEP trước; nếu tên network khác, xem `docker network ls` và đổi `networks.mep.name` trong `compose.yaml`.
- `401` ở A02: kiểm tra AK/SK, host `{{gateway}}` và signing script. A02 phải gửi body none.
- `401/403` ở P02/P04: kiểm tra token lấy từ chính appId đó và đã gắn Bearer token.
- Service đăng ký được nhưng gateway không gọi được app: kiểm tra Postman đã trust `gateway.crt`, rồi thử `GET http://127.0.0.1:18081/health`, rồi kiểm tra `docker compose logs mec-hello-app` và URI upstream trong service response.
