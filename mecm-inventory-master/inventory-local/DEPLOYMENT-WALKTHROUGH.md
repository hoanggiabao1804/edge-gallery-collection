# Giải thích triển khai từng bước

1. **Chọn phạm vi repo.** `inventory/` là kho bản ghi MEPM, MEC host, app, AppD rule, app repository/store và API sync. `mecm-north/` là API mặt Bắc cho host, package, system images. Vì chúng có `pom.xml`/`application.yaml` riêng, Compose build hai image từ cùng một Dockerfile với `MODULE=inventory` và `MODULE=mecm-north`.
2. **Khắc phục phụ thuộc build mà không sửa source.** Cả hai Maven module kế thừa `org.edgegallery:eg-parent:1.0.0`, không nằm trong repo. Bản parent POM có sẵn ở `user-mgmt-local/dependencies/` được sao chép vào `inventory-local/dependencies/` rồi `mvn install -N` trong build stage. Đây là artifact build, không patch Java/POM nguồn. `-DskipTests` chỉ bỏ test trong bước đóng image; các health và integration smoke được kiểm tra riêng.
3. **Dockerfile nhiều stage.** `maven:3.8.8-eclipse-temurin-8` compile đúng JDK8 mà source dùng; stage runtime `eclipse-temurin:8-jre` chỉ chứa JAR và curl cho healthcheck, chạy uid 166 không phải root. Dockerfile.dockerignore loại `target`, `.env`, tài liệu và Postman khỏi build context.
4. **PostgreSQL.** `postgres:12.3` dùng volume `postgres-data`. `init-dbs.sh` tạo hai DB `inventorydb` và `northdb` trong lần khởi tạo volume đầu tiên. Hai module dùng cùng server/credential nhưng database tách biệt. `depends_on: service_healthy` tránh ứng dụng boot trước DB.
5. **Cấu hình ứng dụng.** Compose truyền `SC_ADDRESS=http://service-center:30100` để đăng ký ServiceComb; `AUTH_SERVER_ADDRESS=http://user-mgmt-be:8067` để lấy khóa JWT từ User Management; `SSL_ENABLED=false` cho lab HTTP. Inventory nghe 8093, North nghe 8103. Các port publish chỉ ở 127.0.0.1 (`38093`, `38103`) để Postman gọi trên host.
6. **Mạng.** Cả hai tham gia network User Management để gọi BE/ServiceCenter; cùng network `inventory` để North gọi Inventory theo `http://inventory:8093`. DB chỉ ở network `inventory`. Proxy tham gia `inventory`, `applcm`, `apprulemgr`, vì Inventory lưu MEPM bằng **một** địa chỉ IPv4 và port, còn lab chạy AppLCM và AppRuleMgr trong hai Compose khác nhau.
7. **Proxy MEPM.** Nginx trên cổng nội bộ 8080 dùng Docker DNS động (`127.0.0.11`) để cập nhật IP upstream sau restart và giữ nguyên path `/lcmcontroller/...` → `lcmcontroller:8094` và `/apprulemgr/...` → `apprulemgr:8096` và `/rescontroller/...` → `rescontroller:8098`. `mepmIp` là IP proxy trong network `inventory-local_inventory`, lấy bằng `get-mepm-ip.sh`; `mepmPort=8080`. Không dùng host IP Minikube cho trường này. Lựa chọn IP thay vì DNS là do DTO nguồn kiểm tra `mepmIp` bằng regex IPv4.
8. **Kiểm thử.** `smoke.py` thử 200 của hai health và 401 của các API cần token, không ghi DB. Với token MECM có thể chạy `python3 smoke.py --token-file /path/to/mecm-token.txt`; để thử North thêm `--north-token-file /path/to/appstore-token.txt`; file chứa token nên lưu ở nơi riêng và xóa sau kiểm thử. Postman collection bao phủ 49 route được trích từ mapping trong source.

Luồng khả dụng sau khi có token: tạo MEPM record (Ixx `/mepms`) với IP proxy; tạo MEC host ở Inventory, request này forward sang AppLCM; lấy host qua North nếu token mang role `APPSTORE_*`; đồng bộ host/AppD rule. Việc triển khai app thực tế tiếp tục dùng AppLCM/Minikube, không do Inventory tự tạo workload.

## Sơ đồ kết nối

```mermaid
flowchart LR
  Postman -->|127.0.0.1:38093| Inv[Inventory :8093]
  Postman -->|127.0.0.1:38103| North[MECM North :8103]
  North -->|HTTP| Inv
  Inv --> DB[(PostgreSQL inventorydb)]
  North --> DB2[(PostgreSQL northdb)]
  Inv & North --> SC[ServiceCenter :30100]
  Inv & North --> UM[User Management BE :8067]
  Inv -->|MEPM IP:8080| Proxy[mepm-proxy]
  Proxy --> LCM[AppLCM :8094]
  Proxy --> Rules[AppRuleMgr :8096]
  North -.-> APM[APM/AppO/AppStore: cần triển khai thêm]
```
