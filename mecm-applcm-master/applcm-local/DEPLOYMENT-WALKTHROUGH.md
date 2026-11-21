# Giải thích triển khai App LCM local

## 1. Vai trò và đường dữ liệu

`lcmcontroller` quản lý MEC host, package, instance và gọi MEP. `rescontroller` cung cấp API quản lý tài nguyên VM, image, network, security group, flavor. `k8splugin` thực thi luồng Kubernetes/Helm; `osplugin` thực thi luồng OpenStack. Hai plugin dùng gRPC, không có HTTP REST cho Postman. Mỗi module dùng database riêng trên cùng PostgreSQL.

```text
Postman → :38094 LCM ─→ mep-mm5.mep:80 (MEP)
                    ├→ k8splugin:8095 / osplugin:8234
                    └→ postgres:5432
Postman → :38098 Resource ─→ plugins / postgres
```

## 2. Chuẩn bị

Đặt repo này cùng cấp `mep-master`. `prepare.py` tạo `.env` với mật khẩu ngẫu nhiên nếu chưa tồn tại và kiểm tra CA của MEP. `compose.sh` chỉ gọi prepare rồi chuyển tham số sang Docker Compose. Chạy `docker compose config --quiet` trước build để kiểm tra YAML, biến môi trường và đường dẫn. Volume mount chứng chỉ từ `../../mep-master/mep-local/secrets/gateway.crt`: source LCM đọc CA ngay cả với MEP HTTP, nên file vẫn cần. Đây là CA public, không phải private key.

## 3. Dockerfile.go

Stage `patched-source` copy từng module từ checkout vào `/src`, rồi chạy `patch --batch --fuzz=0 -p1` nếu có `patches/<module>.patch`. Patch lệch source làm build fail, tránh áp dụng nhầm. Với `lcmcontroller`, stage này còn áp dụng `lcmcontroller-auth.patch`, `lcmcontroller-host-list.patch` và `lcmcontroller-remove-config.patch`; hai patch sau lần lượt sửa L11 đọc tenant ID không có trong path và L18 truyền ngược `hostIp`/`tenantId` cho gRPC client. Stage `build` dùng Go 1.14.2 phù hợp dependency cũ, tải `go.mod/go.sum`, dùng cache BuildKit và biên dịch binary tĩnh. Stage runtime dùng Alpine, Python 3 cho `entrypoint.py`, copy binary, `conf`, `views`; không mang Go compiler vào container chạy. Process chạy user 166. File `Dockerfile.go.dockerignore` loại test/corpus và `.env` khỏi context.

`entrypoint.py` tạo cấu hình runtime ở `/usr/app/conf` từ bản gốc nằm trong image ở `/opt/applcm/conf`. Với LCM/resource, `client_ssl_enable=false` để dùng gRPC plaintext nội bộ, `query_ssl_enable=false` để gọi MEP MM5 HTTP, `DB_SSL_ROOT_CERT` trỏ CA được mount. Với K8s plugin, file YAML runtime mở gRPC trên 8095 và tắt DB SSL. Cấu hình này dành cho lab local.

## 4. Dockerfile.osplugin

Python 3.8 phù hợp các package cũ trong `osplugin/requirements.txt`. Pin pip/setuptools/Cython để cài dependency đời cũ, rồi dùng requirements gốc. `psycopg2-binary` chứa libpq nên không cần cài `libpq5` từ Debian Bullseye (repo package cũ có thể trả 404). Dockerfile copy `config-pro.ini` thành `config.ini` **trong image**; biến môi trường Compose truyền DB và tắt SSL. Chạy user 166, không publish gRPC 8234 ra host. `Dockerfile.osplugin.dockerignore` cắt context build.

## 5. Compose

`postgres` dùng 12.3, có health check `pg_isready` và volume `postgres-data`. LCM mount `lcm-packages` tại `/usr/app/packages` để giữ CSAR L19; K8s plugin mount `k8s-artifacts` tại `/usr/app/artifacts` để giữ kubeconfig L17 và package L31. Không dùng bind mount cấu hình vào source checkout. `init-dbs.sh` tạo bốn database chỉ ở lần khởi tạo volume đầu. Nếu cần thay đổi DB sau này, init script không tự chạy lại. LCM/resource/K8s/OS chờ PostgreSQL healthy trước khi start.

Network `applcm` chứa DB và plugin. Chỉ LCM tham gia thêm external network `mep-local_mep`, vì source gọi cố định `mep-mm5.mep` khi truy vấn capability. MEP local đã cấp alias này cho proxy, nên không cần sửa source hay hosts file. `API_GW_ADDR=mep-api-gw.mep` trỏ Kong của MEP local. `MEP_SERVER=mep-mm5.mep` và `MEP_PORT=80` cho cả L24/L25 lẫn rollback/terminate app instance: proxy Nginx lắng nghe cổng 80 và chuyển tiếp tới `mepserver:8088`. Dùng `MEP_PORT=8088` chỉ phù hợp khi gọi thẳng `mepserver`; L24/L25 lại dùng hostname proxy cố định nên sẽ bị `connect: connection refused`. HTTP API bind `127.0.0.1` trên host và dùng cổng 38094/38098 để tránh xung đột. DB/gRPC chỉ lắng nghe trong Docker network. Health check HTTP gọi đúng `/v1/health`; health check plugin mở TCP tới gRPC listener. TCP healthy chưa xác minh Kubernetes/OpenStack reachable.

## 6. Chạy và xác minh tích hợp

Chạy `docker compose up -d --build` và `docker compose ps`. `GET /lcmcontroller/v1/mep/services` đi qua LCM tới `mep-mm5.mep:80/mep/service_govern/v1/services`; thấy service `mec-hello-app` là bằng chứng tích hợp MEP. `mep-agent/v1/token` cấp token MP1, không phải `access_token` MECM cho các endpoint quản lý. Để test đầy đủ các luồng có auth, cần user-management MECM, host/cluster hoặc OpenStack thực và dữ liệu tương ứng. Xem checklist API cho từng route.

## 7. Source sạch

Không sửa bốn module gốc. Mọi điều chỉnh source phải đặt patch trong `applcm-local/patches/`, liệt kê ở [SOURCE-CHANGES.md](SOURCE-CHANGES.md). Cấu hình runtime và copy `config.ini` chỉ tồn tại trong container/image. Khi source thay đổi, patch không khớp sẽ làm build fail và phải review lại.
