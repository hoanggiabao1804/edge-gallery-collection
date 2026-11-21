# Giải thích triển khai AppRule Mgr local

## 1. Vai trò và luồng request

`routers/router.go` đăng ký 7 endpoint: health, CRUD AppD và đồng bộ thay đổi/xóa. CRUD không ghi trực tiếp vào MEP database: `controllers/rulemgr.go` gọi `controllers/apprulefacade.go`, `restclient.go` gửi HTTP tới MM5, chờ task `configResult=SUCCESS`, rồi ghi bản ghi đồng bộ vào PostgreSQL riêng của AppRule Mgr.

```text
Postman -> 127.0.0.1:38096 -> apprulemgr:8096 -> mep-mm5.mep:80 -> mepserver:8088
                                           |
                                           +-> postgres:5432 (apprulemgrdb)
```

`tenantId` là UUID trên URL. Nếu sau này dùng MECM User Management, nó phải khớp `userId` trong JWT. `appInstanceId` là UUID của AppD trên MEP; không phải `serInstanceId` của service MP1. Source MEP là bên thực thi DNS/traffic rules; AppRule Mgr chỉ điều phối và lưu record để đồng bộ với MEPM/Inventory.

## 2. Chuẩn bị trước Compose

`prepare.py` kiểm tra chứng chỉ công khai của MEP local và tạo `.env` với DB password ngẫu nhiên nếu chưa có. Mật khẩu dài 12 ký tự, có chữ và số, phù hợp bộ kiểm tra DB password của source. `compose.sh` chỉ chạy prepare rồi chuyển nguyên tham số vào `docker compose`; nó không sửa source và không xóa volume. Network `mep-local_mep` được tạo bởi stack MEP trước đó, nên phải khởi động MEP trước.

## 3. Dockerfile và patch

Stage `patched-source` dùng Alpine, copy các file source cần build vào `/src`, rồi chạy `patch --batch --forward --fuzz=0 -p1`. Patch lệch source làm build dừng, buộc kiểm tra lại thay đổi. Patch thêm `GetMepScheme()`; mặc định vẫn là HTTPS như upstream, còn Compose truyền `MEP_SCHEME=http` để đi tới proxy MM5 trong Docker network. Cả URL AppD và URL poll task đều dùng scheme này. Patch cũng sửa hai JSON tag `appDnsRule` thành `appDNSRule` đúng contract MEP, và ngăn ghi DB khi MM5 trả lỗi. Nếu không có guard này, MEP từ chối AppD rỗng nhưng AppRule Mgr upstream vẫn tạo record local sai. Không file nào trong checkout bị sửa. `Dockerfile.dockerignore` loại test, tài liệu Postman và `.env` khỏi build context.

Stage `build` dùng Go 1.14.2 phù hợp `go.mod` (`go 1.14`), tải module bằng cache BuildKit rồi tạo binary tĩnh với `CGO_ENABLED=0`. Stage runtime dùng Alpine nhỏ hơn, chỉ chứa binary, config template, views, Python entrypoint và CA certificate. App chạy UID/GID 166, cap Linux bị drop và cổng nội bộ là 8096.

Không chạy `start.sh` upstream vì script đó bắt buộc đủ ba file TLS server dù HTTP đã bật và có dòng `$(IS_HTTPS)` không chạy được như biến môi trường. `entrypoint.py` tạo `conf/app.conf` trong container từ template upstream: bật HTTP, tắt HTTPS server, chọn `pgDb`, dùng DB không TLS trong network riêng, trỏ `SSL_ROOT_CERT`/`DB_SSL_ROOT_CERT` tới public CA đã mount, và giảm poll task xuống tối đa 10 lần cách 1 giây cho lab. Sau đó `exec` binary để tín hiệu dừng container đi đúng process. Thay đổi runtime config chỉ tồn tại trong container.

## 4. Compose và kết nối MEP

`postgres` dùng image PostgreSQL 12.3, một volume để giữ dữ liệu và healthcheck `pg_isready`. Tên DB/user/mật khẩu được truyền qua môi trường; source tự tạo schema bằng Beego ORM `RunSyncdb` khi AppRule Mgr start. `apprulemgr` đợi PostgreSQL healthy rồi start. Chỉ AppRule Mgr tham gia external network MEP; PostgreSQL ở network riêng `apprulemgr`.

Source ghép `https://` cố định, còn `mep-mm5.mep` trong MEP local là proxy Nginx HTTP ở cổng 80. Compose truyền `MEP_SCHEME=http`, `MEP_SERVER_ADDR=mep-mm5.mep`, `MEP_SERVER_PORT=80`; patch cho phép cả request AppD lẫn request poll task dùng đúng URL. CA công khai của MEP vẫn được mount vì `DoRequest()` hiện tạo TLS config trước cả request HTTP. Không mount private key. Host port bind `127.0.0.1:38096` để tránh xung đột với 8096 upstream và chỉ phục vụ lab local.

Healthcheck gọi `/apprulemgr/v1/health` từ trong container. Healthy không chứng minh MM5 hoặc PostgreSQL đã xử lý AppD thành công. Dùng `wget` tới `mep-mm5.mep/healthcheck` từ container và chạy AR02–AR05 để xác minh end-to-end.

## 5. Postman và xác thực

Collection có AR01–AR07 đúng method/path của `routers/router.go`, environment có `appruleBase`, `tenantId`, `appInstanceId`, `appName`, `mecmToken` và `appRuleTaskId`. Request CRUD dùng script kiểm UUID; response tạo/sửa/xóa lưu task ID và kiểm `configResult=SUCCESS`. MEP từ chối AppD không có DNS/traffic rule (`no modification data found in the input`), nên body ví dụ có một DNS rule dùng domain `.test.` duy nhất và IP tài liệu `192.0.2.10`; AR04 đổi TTL từ 30 lên 60, rồi AR03 xác minh giá trị mới. AR02/AR04 gửi header `Origin: MEPM` để record có `syncStatus=false`, nhờ đó AR06 trả dữ liệu rồi đánh dấu đã sync. Không có header này, AR06 thường trả rỗng.

`mecmToken` là JWT do User Management MECM cấp, không phải token MEP Agent. Source hiện chấp nhận token rỗng và nhánh kiểm token có lỗi; `.env` cũng chưa cấu hình `JWT_PUBLIC_KEY`. Collection lab không mặc định gắn token, và AppRule Mgr chỉ publish vào loopback. Script `guard-mecm-token.js` chỉ dùng sau khi tích hợp User Management và sửa validator bằng patch riêng. Header mà source đọc khi gọi trực tiếp là `access_token`, không phải Bearer Authorization.

## 6. Giới hạn hiện tại

AppRule Mgr không tạo MEC app instance hay MEC service; nó cấu hình AppD trên MEP. AppD đã tồn tại sẽ làm AR02 trả lỗi duplicate; tạo UUID mới hoặc dùng AR03/AR04 với ID cũ. Bộ fixture Postman dùng một DNS rule thử nghiệm, vì MEP không chấp nhận rule rỗng; DNS/traffic rule ngoài lab còn phụ thuộc cấu hình MEP DNS/dataplane. Hai route sync là GET nhưng source đánh dấu record đã đồng bộ hoặc xóa stale record sau response, do đó chỉ chạy khi chủ đích thử đồng bộ. Các model upstream hiện không giữ đầy đủ mọi thuộc tính rule như `state`; xem [SOURCE-CHANGES.md](SOURCE-CHANGES.md) trước khi dùng payload phức tạp.
