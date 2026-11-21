# Triển khai User Management BE local: từng bước và lý do

## 1. Luồng mong muốn

User Management là identity service chung của EdgeGallery. Ta dùng API có sẵn `POST /v1/accesstoken` với `userFlag`/`password` để lấy JWT; không cần trang đăng nhập. JWT chứa `userId`, `user_name`, `authorities` và `exp`. MECM AppLCM/AppRuleMgr đọc token trong header `access_token` và so khớp role/tenant. MEPM FE local vẫn dùng `/lcmcontroller/v1/login` kiểu `name`/`key`; hướng dẫn này chưa chuyển dashboard sang SSO.

```text
Postman/smoke -> User Management BE :8067 -> PostgreSQL / Redis / Service Center
                       | ký JWT bằng RSA private key
                       v
Postman -> AppLCM :38094 / AppRuleMgr :38096 -> xác minh bằng RSA public key
```

## 2. `prepare.py` và `.env`

`python3 prepare.py` sinh mật khẩu DB, mật khẩu admin local, OAuth client secret và passphrase bằng CSPRNG; giữ lại khi chạy lần sau. OpenSSL sinh cặp RSA 2048 bit; private key được mã hóa PKCS#8 PBE-SHA1-3DES vì `AuthServerConfig.getKeyPair()` upstream đọc `EncryptedPrivateKeyInfo` bằng Java. Public PEM được đưa vào các service Go. Đổi key rồi dùng lại token cũ sẽ gây 401 vì chữ ký không còn khớp.

Source upstream seed sẵn `admin` với password mặc định. Script tạo bản sao `usermgmtdb-data.sql` trong `.local/` và thay **chỉ hash mật khẩu admin** bằng PBKDF2-HMAC-SHA256, 185000 vòng, salt 8 byte. Đây là đúng định dạng Spring `Pbkdf2PasswordEncoder` của source/parent được đối chiếu với hash seed upstream; `prepare.py` không sửa `src/main/resources`. Spring Boot dùng `SPRING_DATASOURCE_DATA` để chạy bản seed local lúc khởi tạo DB. Sau khi DB tồn tại, đổi `.env` không tự cập nhật mật khẩu trong DB.

## 3. `Dockerfile`

Stage Maven Java 8 trước hết cài `eg-parent` 1.0.0 từ `dependencies/eg-parent-pom.xml`, vì POM source kế thừa parent này và Maven Central không có bản đó. File được lấy từ EdgeGallery commit `8968fff0bf1a96c47632b4e6f160881f2b369272` và nằm trong thư mục local để build không phụ thuộc Gitee lúc chạy. `COPY pom.xml` trước `COPY src` giúp tận dụng cache dependency. `mvn package -DskipTests` tạo fat JAR của Spring Boot; checkstyle/findbugs được tắt ở bước build container nếu cản trở nguồn cũ, còn smoke runtime chứng minh luồng cần dùng.

Stage Java 8 JRE cuối chỉ chứa JAR và `entrypoint.sh`; JDK/Maven không nằm trong runtime. `entrypoint.sh` đọc PEM được mount, export ba biến JWT rồi `exec java -jar`. Image mặc định user 166; Compose override thành UID/GID của người tạo `.local/` để đọc các file 0600 bind mount mà không mở quyền đọc cho mọi user.

## 4. `compose.yaml`

`postgres` lưu người dùng/role và là DB riêng để không tác động DB AppLCM; healthcheck `pg_isready` bảo đảm DB đã nhận kết nối trước BE. `redis` lưu trạng thái mã xác minh/khóa login theo source, có volume riêng. `service-center` là registry ServiceComb mà `application.yaml` dùng qua `SC_ADDRESS`; khác với MEP registry. Bản Docker Hub 1.3.2 được README nêu nhưng không có tag công khai, nên Compose mặc định dùng tag `1.2.0` của project chính thức; có thể đổi `SERVICE_CENTER_IMAGE` trong `.env` nếu môi trường có tag tương thích khác.

`user-mgmt-be` phụ thuộc ba service đó, đặt `POSTGRES_*`, `REDIS_*`, `SC_ADDRESS` đúng DNS Compose. Chỉ bật OAuth client MECM; các client khác tắt để cấu hình local rõ ràng. API bind loopback host `38067`; Service Center host `38100` để kiểm tra; DB/Redis chỉ ở network nội bộ. `LOG_DIR=/tmp` vì user container không có quyền ghi thư mục log upstream `/usr/app/log`; log stdout và file `/tmp` chỉ phục vụ lab. BE chỉ tham gia network User Management: các stack AppLCM/AppRuleMgr đều có service tên `postgres`, nên nối BE vào nhiều network sẽ làm DNS `postgres` mơ hồ và có thể chọn nhầm DB. Các file PEM và SQL mount read-only.

## 5. CSRF và endpoint token

`SecurityConfig` cho phép `POST /v1/accesstoken` nhưng vẫn bật CSRF. Vì thế client phải gọi `GET /health` trước để lấy cookie `XSRF-TOKEN`, giữ cookie và gửi `X-XSRF-TOKEN` ở U02. Backend kiểm password hash trong PostgreSQL và ký JWT bằng private key. Ta giữ nguyên chính sách CSRF upstream; Postman scripts và `smoke.py` tự thực hiện trình tự này.

## 6. Nối JWT với AppLCM/AppRuleMgr

Hai Compose override trong thư mục này đưa public PEM qua `JWT_PUBLIC_KEY`. `connect-mecm.sh` export PEM và chạy Compose base + override để build lại `lcmcontroller`, `k8splugin`, `apprulemgr`. Local Dockerfiles áp thêm patch Auth khi build. Patch sửa ba vấn đề upstream: keyfunc trả raw string thay vì RSA public key; nhánh `!token.Valid` bị đảo; token hợp lệ dẫn tới `err.Error()` khi `err == nil`. Ngoài ra `IsAdminRole` của LCM cũng dùng nhánh đảo. Token rỗng bị từ chối ở validator, nhưng AppLCM có một số handler chọn nhánh `name`/`key` trước đó; xử lý toàn bộ API thành JWT-only nằm ngoài phạm vi demo này.

Nếu network Docker `minikube` tồn tại, `connect-mecm.sh` tự thêm override của `k8s-infra-guide`; k8splugin vẫn kết nối được cluster. Để chạy thủ công tương đương, dùng cả ba file:

```bash
export JWT_PUBLIC_KEY="$(cat .local/public.pem)"
docker compose --project-directory ../../mecm-applcm-master/applcm-local \
  -f ../../mecm-applcm-master/applcm-local/compose.yaml \
  -f ../../k8s-infra-guide/compose.applcm-minikube.yaml \
  -f compose.applcm-auth.yaml up -d --build k8splugin
```

Thứ tự override quan trọng: file base định nghĩa service/network, Minikube thêm network `minikube`, Auth thêm env key. Khi không có network `minikube`, script chỉ dùng base + Auth.

## 7. Xác minh

Chạy `python3 smoke.py --skip-mecm` để chứng minh backend phát token. Sau khi nối MECM, `python3 smoke.py` kiểm token thật được LCM và AppRuleMgr nhận, còn token sai bị 401/403. Bộ Postman U01–U06 tương đương, U02 lưu `mecmToken`/`tenantId` cho các request MECM khác. Test AppLCM L10 thay vì health/proxy MEP vì L10 thực sự kiểm JWT. Khi chưa có host record, L10 sau auth trả 404 `retCode=31303`, còn token sai trả 401; cặp kết quả này vẫn chứng minh xác minh chữ ký. AppRuleMgr AR03 trên AppD ID mới cũng 404 sau auth, còn token sai 401. Muốn kiểm host Minikube, dùng `tenantId` do U02 trả và các ID/host thật theo tài liệu `k8s-infra-guide`.

## 8. Giới hạn và xử lý lỗi

Nếu build Maven lỗi ở parent/dependency, đọc dòng lỗi đầu tiên trong `docker compose build --progress=plain user-mgmt-be`; đây là dependency cũ của source, không nên coi là lỗi MEP. Nếu User Management chưa healthy, xem `docker compose logs user-mgmt-be`, `docker compose ps`; lỗi kết nối DB/Redis/Service Center sẽ thể hiện ở startup. Nếu U02 403, kiểm cookie/CSRF. Nếu U03 401, kiểm public key trong container MECM và chắc chắn đã rebuild patch. Nếu U03 200 mà U04 cũng 200, coi xác minh JWT thất bại và không dùng kết quả đó để kết luận auth hoạt động.
