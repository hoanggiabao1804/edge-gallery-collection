# MEP local từ source clean

Sơ đồ triển khai tập trung: [MEP local](../../diagrams/02-mep-local.md), [kiến trúc liên repo](../../diagrams/01-overall-architecture.md), [service và subscription](../../diagrams/09-service-registration-and-consumption.md).

Đọc hướng dẫn triển khai từng bước và giải thích toàn bộ Compose, Dockerfile, secret, runtime: [DEPLOYMENT-WALKTHROUGH.md](DEPLOYMENT-WALKTHROUGH.md).

Test API bằng Postman: [chuyển từ lab cũ](POSTMAN-MIGRATION.md), [56 request](API-TEST-CHECKLIST.md), [environment mẫu](postman/mep-local.postman_environment.json).

## Kết quả đọc docs

**Có hướng dẫn chạy MEP bằng Docker**, tại:

- [EG-LDVS local development guide](../../docs-master/Projects/MEP/EdgeGallery本地开发验证服务说明书.md), phần `部署指南`, dòng 1624–2005: Docker/OpenSSL, build từ source, Kong 2.0.4-alpine, PostgreSQL 12.3, certificate, JWT RSA, AK/SK, chạy MEPServer/MEPAuth.
- [Installer Guide](../../docs-master/Installer%20Guide/README-en.md): chỉ dẫn sang repo installer/Ansible bên ngoài, không kèm bộ installer trong thư mục docs này.
- [MEP Features](../../docs-master/Projects/MEP/MEP_Features.md): mô tả các khả năng MEP; dòng 171–195 có CLI chạy DNS `-port=8053 -managementPort=8080 -loadBalance`, được dùng trong Compose.

Hướng dẫn EG-LDVS mô tả phiên bản cũ chỉ có bốn thành phần chính; source clean này
còn có DNS, healthcheck và healthcheck-m. Bộ Compose mở rộng để chạy **đủ 5 binary
của repo** và dependency của chúng. MEP-Agent trong docs là repo khác, không có trong
source này; LCM/Inventory cũng không có. Không tạo mock để giả các dependency đó.

Bộ triển khai dùng lại kinh nghiệm lab trước nhưng build source từ chính thư mục clean
hiện tại. Tất cả file triển khai và patch nằm trong `mep-local/`.
Xem [SOURCE-CHANGES.md](SOURCE-CHANGES.md) để biết chính xác phần nào được điều chỉnh.

Khác với hướng dẫn gốc, HTTPS chỉ kết thúc ở Kong, backend Docker dùng HTTP.
Các cổng publish đều bind 127.0.0.1. Giữ JWT signing/verification và plugin appid-header;
không bỏ xác thực Mp1. Dataplane `none` là implementation sẵn có, không điều khiển UPF thật.

## Bắt đầu

Yêu cầu Docker Engine + Compose + buildx, Python 3, OpenSSL 3, kết nối tải image/module.
Chạy trong **source clean**:

```bash
cd /home/msi/Documents/mec/edge_gallery/mep-master
python3 mep-local/prepare.py
cp -n mep-local/.env.example mep-local/.env
sh mep-local/compose.sh config --quiet
sh mep-local/compose.sh build
sh mep-local/compose.sh up -d --wait --wait-timeout 240
python3 mep-local/smoke.py
python3 mep-local/verify-source.py
```

`prepare.py` chạy lại sẽ giữ credential, không xoay khóa. Thư mục secrets phải đầy đủ;
không xóa/tạo lại khóa khi vẫn giữ database/volume cũ. Nếu cần xem credential để dùng
Postman, mở `mep-local/secrets/bootstrap.json` tại máy, không đưa vào git.

Máy hiện tại có symlink buildx trong `~/.docker` bị hỏng. Bộ triển khai đã tạo
`.docker-cli/config.json` riêng trỏ `/usr/libexec/docker/cli-plugins`; compose.sh tự dùng
nếu file đó tồn tại. Không sửa Docker config toàn cục. Trên máy khác có Docker bình thường,
không cần thư mục `.docker-cli` này.

`.env.example` dùng mirror.gcr.io cho đúng các phiên bản upstream mà docs yêu cầu,
Go 1.14.2, runtime Alpine 3.20 và Nginx 1.26.3. Nếu mirror không truy cập được,
đổi các biến *_IMAGE về image upstream tương ứng. Elasticsearch dùng registry Elastic.

## Thành phần

| Service | Chức năng |
|---|---|
| postgres-db | DB Kong và MEPAuth, volume riêng |
| kong-migrations | Job bootstrap/migrate; exited 0 là bình thường |
| kong-service | API gateway, JWT, plugin appid-header từ source |
| mepserver | Mp1/Mm5, embedded etcd lưu trong volume |
| mepauth | AK/SK → JWT, quản lý credential |
| dns-server | REST record management và DNS UDP |
| mep-elasticsearch | HTTP-log/governance backend, không publish host |
| mep-mm5 | Proxy cho hostname hardcode `mep-mm5.mep` của http-log |
| mep-ntp | Chrony, không sửa đồng hồ host (`-x`), không privileged |
| healthcheck | Edge probe; health của process khác health của dependency |
| healthcheck-m | Center probe; muốn chạy workflow tenant phải có Inventory thật |

## Cổng local

| API | URL / port |
|---|---|
| Gateway HTTPS | `https://127.0.0.1:28443` |
| Gateway HTTP lab | `http://127.0.0.1:28000` |
| Kong Admin | `http://127.0.0.1:28001` |
| MEP direct | `http://127.0.0.1:28088` |
| MEPAuth direct | `http://127.0.0.1:28090` |
| DNS management | `http://127.0.0.1:28080` |
| DNS UDP | `127.0.0.1:28053` |
| Edge healthcheck | `http://127.0.0.1:33759` |
| Center healthcheck | `http://127.0.0.1:33757` |

Smoke mặc định gọi gateway HTTPS, kiểm tra certificate bằng `secrets/gateway.crt`;
không tắt certificate verification. Trong Postman, import certificate đó làm CA và dùng
gateway 28443. Signature Host phải có đúng port mới. Endpoint Mp1 là
`/mep/mec_service_mgmt/v1/...`, token `/mep/token`; không dùng prefix ví dụ cũ
`/mepserver`/`/mepauth` trong docs cho source hiện tại.

```bash
curl http://127.0.0.1:28088/health
curl http://127.0.0.1:28090/health
curl --cacert mep-local/secrets/gateway.crt \
  https://127.0.0.1:28443/mep/mec_service_mgmt/v1/transports
# Request cuối chưa có JWT: kỳ vọng 401, không phải 200.
```

## Quản lý và kiểm tra

```bash
sh mep-local/compose.sh ps -a
sh mep-local/compose.sh logs --tail=100 mepserver mepauth
sh mep-local/compose.sh stop
sh mep-local/compose.sh up -d --wait --wait-timeout 240
sh mep-local/compose.sh down
```

`down` giữ dữ liệu; `down -v` xóa dữ liệu nên không dùng khi chỉ muốn dừng lab.
Smoke tạo/xóa service và record DNS test riêng, đọc timing, không xóa dữ liệu ứng dụng có sẵn.
Nếu đổi port trong .env, truyền các tùy chọn endpoint tương ứng cho smoke.py (`--help`).
NTP health cần upstream UDP/123 thực; không tự giả stratum nếu mạng chặn NTP.

LCM mặc định dùng `http://lcmcontroller:8094` trên network MEP; `healthcheck-m` dùng `http://inventory:8093`; Inventory Compose tham gia network MEP sau khi MEP đã khởi động. Cần chạy Inventory trước khi thử C02. Có thể ghi đè bằng `LCM_HEALTH_URL`, `INVENTORY_URL`, `EDGE_IP`.
Không có các dependency này thì C02 tenant workflow chưa kiểm thử end-to-end;
logic edge dùng MEP **hoặc** LCM, nhưng hiện controller ghi HTTP 500 ngay khi gọi LCM thất bại trước khi kiểm tra MEP; vì vậy thiếu LCM vẫn có thể trả 500 dù MEP healthy. Không dùng healthy của container
để kết luận đã có toàn bộ nền tảng EdgeGallery.

Certificate local cũng được mount vào `ssl/trust.cer` để MEPServer khởi tạo notification handler. Callback/notification còn cần receiver; receiver HTTPS khác phải được cấu hình trust/domain phù hợp. Xem kết quả đã chạy
và giới hạn cụ thể trong [VALIDATION.md](VALIDATION.md).
