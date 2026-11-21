# Triển khai AppO local, giải thích từng bước

1. **Xác định vai trò.** Source có một Maven module `appo`, 46 route trong 9 handler. `AppOrchestratorHandler` nhận yêu cầu vòng đời, `AppRuleHandler` điều phối AppD, `AppoDbHandler` đọc trạng thái, `AppoSyncHandler` đồng bộ với AppLCM, các `ResourceMgr*Handler` chuyển tiếp yêu cầu tài nguyên đến ResController. Camunda chạy BPMN trong `src/main/resources/bpmn/` và lưu trạng thái engine vào PostgreSQL.
2. **Build JDK8 không sửa source.** Maven cần parent `org.edgegallery:eg-parent:1.0.0`; bản parent POM đã dùng ở các stack local được đặt trong `appo-local/dependencies`. Dockerfile cài parent trong build stage, compile JAR bằng JDK8, rồi chép JAR sang JRE8 nhỏ hơn. Runtime dùng uid 166, curl cho healthcheck. Dockerfile.dockerignore bỏ test, target, `.env` và tài liệu khỏi context. Không patch Java/POM.
3. **PostgreSQL.** DB `appodb` và volume `postgres-data` riêng AppO. Source dùng Flyway migration V1/V2 cho bảng AppO và Camunda tạo thêm bảng engine; vì thế lần boot đầu có nhiều bảng. `depends_on: service_healthy` chờ DB sẵn sàng. Volume `packages` gắn `/usr/app/packages` cho file AppO xử lý; không trộn với volume APM.
4. **Cấu hình Compose.** `SSL_ENABLED=false` cho lab HTTP, `LISTEN_IP=0.0.0.0`, publish 8091 của container ra `127.0.0.1:38091` trên host. `AUTH_SERVER_ADDRESS=http://user-mgmt-be:8067`, `SC_ADDRESS=http://service-center:30100`. Mật khẩu DB chỉ ở `.env`, không commit.
5. **Mạng.** AppO tham gia `inventory-local_inventory` để gọi `inventory:8093`, `mecm-apm:8092` và để MECM North gọi `mecm-appo:8091`. Tham gia `user-mgmt-local_user-mgmt` cho auth/ServiceCenter; DB chỉ nằm trên network riêng `appo-local_appo`.
6. **Đường xuống MEPM/VIM.** AppO hỏi Inventory về host và MEPM. Vì DTO Inventory yêu cầu `mepmIp` dạng IPv4 và lab tách AppLCM/AppRuleMgr/ResController thành các container, `inventory-local/mepm-proxy.conf` gom chúng tại một IP:port: `/lcmcontroller/` → AppLCM 8094, `/apprulemgr/` → AppRuleMgr 8096, `/rescontroller/` → ResController 8098. Lấy IP proxy bằng `mecm-inventory-master/inventory-local/get-mepm-ip.sh`, đăng ký port 8080. Nếu recreate proxy làm IP đổi, cập nhật bản ghi MEPM/host.
7. **Phạm vi thử thật.** Health/DB/đăng ký ServiceCenter và kết nối North–AppO–APM–Inventory có thể xác minh ngay. Tạo instance thành công cần JWT đúng role/tenant, APM package thật, Inventory host+MEPM thật, AppLCM và Minikube sẵn sàng. Nhóm VM/resource cần plugin/VIM OpenStack tương ứng; Minikube chỉ đáp ứng nhánh Kubernetes đã có trong AppLCM.
8. **Postman.** Collection được tạo theo 46 mapping source. Pre-request gắn `access_token`; AO01 post-response lấy `response.app_instance_id` lưu thành `appInstanceId`. AO08 health không cần token. `smoke.py` chỉ gọi GET health và DB-list, không ghi dữ liệu.

```mermaid
flowchart LR
  Client[Postman / MECM North] --> AppO[AppO :8091]
  AppO --> DB[(PostgreSQL appodb + Camunda)]
  AppO --> APM[APM :8092]
  AppO --> Inventory[Inventory :8093]
  AppO --> SC[ServiceCenter]
  AppO --> UM[User Management BE]
  Inventory --> Proxy[MEPM proxy :8080]
  AppO -->|MEPM IP từ Inventory| Proxy
  Proxy --> LCM[AppLCM :8094]
  Proxy --> Rules[AppRuleMgr :8096]
  Proxy --> RC[ResController :8098]
  LCM --> K8s[Minikube]
  RC -.-> VIM[VIM / plugin phù hợp]
```
