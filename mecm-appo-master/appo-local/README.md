# MECM AppO local

AppO (Application Orchestrator) điều phối tạo, instantiate, cấu hình và terminate MEC app instance bằng Camunda/BPMN; đồng thời cung cấp API AppD, trạng thái và Resource Manager. Stack này chạy AppO `127.0.0.1:38091` và PostgreSQL riêng. AppO dùng Inventory để tìm host/MEPM, APM để lấy package, User Management BE để xác thực JWT, và chuyển các thao tác xuống AppLCM/AppRuleMgr/ResController qua địa chỉ MEPM đã đăng ký.

## Khởi động

Cần Docker Compose và các stack `user-mgmt-local`, `inventory-local`, `apm-local`, `applcm-local`, `apprulemgr-local` đang chạy. Từ `edge_gallery/mecm-appo-master/appo-local`:

```bash
test -f .env || cp .env.example .env
# sửa APPO_DB_PASSWORD nếu đây là lần tạo DB đầu tiên
./compose.sh up -d --build
./compose.sh ps
python3 smoke.py
```

Giữ mật khẩu DB cũ khi đã có volume. `./compose.sh down` giữ dữ liệu; `down -v` xóa PostgreSQL và file package AppO. Health tại `http://127.0.0.1:38091/appo/v1/health`.

## Kiểm tra kết nối

```bash
docker exec inventory-local-mecm-north-1 curl -i http://mecm-appo:8091/appo/v1/health
docker exec appo-local-mecm-appo-1 curl -i http://mecm-apm:8092/apm/v1/health
docker exec appo-local-mecm-appo-1 curl -i http://inventory:8093/inventory/v1/health
```

Ba lệnh cần trả 200. AppO cũng đăng ký vào ServiceCenter và lấy khóa JWT từ User Management BE. API dữ liệu cần header `access_token` với MECM JWT thuần, không dùng Bearer Auth. Dùng token lấy từ login U02 hiện hành; mật khẩu admin trong `.env` User Management cũ không còn khớp account đang chạy.

## Quy trình kiểm thử có ý nghĩa

Import [collection Postman](postman/appo-local.postman_collection.json) và [environment](postman/appo-local.postman_environment.json). [Checklist](API-TEST-CHECKLIST.md) có đủ **46 route**. Xem [hướng dẫn Postman](postman/README.md) để biết thứ tự và biến cần điền.

Với MEC hello app: đăng ký `mepmIp`/`mepmPort=8080` và host trong Inventory; APM có package ID; dùng **AO01** tạo app instance (`appPackageId` là ID package của APM, `appId` là ID ứng dụng 32 hex, `mecHost` là IP Minikube). Response 202 chứa `response.app_instance_id`; script lưu thành `appInstanceId`. Sau đó thử AO16/AO03 để xem trạng thái, AO02 để instantiate, AO13/AO14 cho rule và AO04 để terminate. AppO thực hiện các bước bất đồng bộ; luôn kiểm tra trạng thái, logs và workload Minikube trước khi tuyên bố thành công.

Nhóm AO22–AO46 gọi ResController/VIM. Các route flavor, VM server, OpenStack network/security group/image không có đối tượng tương ứng đầy đủ trong Minikube. Proxy đã có đường `/rescontroller/`, nhưng muốn test thành công các route này cần VIM/OpenStack phù hợp và plugin được cấu hình, không thể coi HTTP kết nối thành công là thao tác tài nguyên thành công. Xem [validation](VALIDATION.md).

[Giải thích triển khai](DEPLOYMENT-WALKTHROUGH.md) và [ghi nhận thay đổi](SOURCE-CHANGES.md) mô tả cấu hình; source gốc không bị chỉnh.
