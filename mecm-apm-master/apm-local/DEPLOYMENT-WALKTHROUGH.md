# Triển khai APM local, giải thích từng phần

1. **Phạm vi.** Repo chỉ có một Maven module `apm`, một `application.yaml` và hai controller (`ApmHandler`, `ApmSyncHandler`). Không cần dựng Java service khác bên trong repo. Cổng nguồn là 8092.
2. **Build.** `pom.xml` kế thừa `eg-parent:1.0.0` không có trong repo. Dockerfile cài parent POM đã dùng thành công ở local stack khác vào Maven build stage, sau đó compile APM trên JDK8. Image runtime chỉ chứa JRE8, JAR và curl healthcheck, chạy uid 166. `Dockerfile.dockerignore` loại test, target, `.env`, Postman ra khỏi build context. Source Java/POM không bị sửa; không có patch.
3. **Database.** Compose chạy PostgreSQL 12.3 riêng cho APM (`apmdb`); `application.yaml` đã khai báo `spring.datasource.schema` trỏ migration SQL. Khi boot, source tạo sáu bảng. Volume DB giữ bản ghi qua restart. Healthcheck DB + `depends_on` ngăn APM khởi động quá sớm.
4. **Package volume.** Source lưu file ở `/usr/app/packages`; volume `packages` gắn đúng path và image cấp quyền cho uid 166. Nếu mất volume này, DB có thể vẫn còn packageId nhưng file CSAR không còn để download/distribute.
5. **Service discovery và auth.** `SC_ADDRESS` nối ServiceCenter; `AUTH_SERVER_ADDRESS` nối User Management BE để lấy public key JWT. `SSL_ENABLED=false` áp dụng HTTP trong lab; khác production TLS. API publish chỉ trên localhost host để Postman gọi.
6. **Mạng liên repo.** APM tham gia network `inventory-local_inventory` nên `INVENTORY_ENDPOINT=inventory`, `INVENTORY_PORT=8093` hoạt động; MECM North cũng ở network này nên gọi `mecm-apm:8092`. APM tham gia network `user-mgmt-local_user-mgmt` để nối `service-center` và `user-mgmt-be`. DB chỉ ở network riêng `apm-local_apm`.
7. **Phân phối và image.** APM có thể hỏi Inventory để xác định MEPM, sau đó gọi AppLCM qua IP/port MEPM đã đăng ký. Inventory-local cung cấp `mepm-proxy:8080` cho AppLCM/AppRuleMgr. `PUSH_IMAGE=false` chỉ bỏ bước đẩy image lên repository bên ngoài; Minikube vẫn cần image đã load sẵn theo CSAR demo. AppStore và repository là các tùy chọn luồng package khác, chưa được dựng trong lượt này.
8. **Kiểm thử.** `smoke.py` chỉ GET health và list packages, tránh ghi/xóa dữ liệu. Collection có 18 route; AP01 có post-response lưu `appPackageId`, `appId`, `shortPackageId`. Chưa thể chạy request có JWT khi không có mật khẩu/token hiện hành của User Management; không tự reset account.

```mermaid
flowchart LR
  User[Postman/MEPM FE] --> APM[APM :8092]
  North[MECM North] --> APM
  APM --> DB[(PostgreSQL apmdb)]
  APM --> Files[(packages volume)]
  APM --> Inventory[Inventory :8093]
  APM --> SC[ServiceCenter :30100]
  APM --> UM[User Management BE :8067]
  Inventory --> Proxy[MEPM proxy :8080]
  Proxy --> LCM[AppLCM :8094]
  LCM --> K8s[Minikube MEC host]
```
