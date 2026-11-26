# Triển khai MEP local: từng bước và giải thích cấu hình

Tài liệu mô tả đúng bộ triển khai đã tạo ngày **09/10/2026**, trong:

```text
/home/msi/Documents/mec/edge_gallery/mep-master/mep-local
```

Đây là bản source clean ở `Documents`, khác bản lab cũ ở `Downloads`.
Các lệnh bên dưới mặc định chạy tại thư mục **mep-master**, trừ khi có ghi khác.
Tài liệu giải thích cấu hình, không yêu cầu chạy lại toàn bộ các lệnh nếu stack đang hoạt động.

## Mục lục

1. [Căn cứ từ docs và phạm vi](#1-căn-cứ-từ-docs-và-phạm-vi)
2. [Kiến trúc triển khai](#2-kiến-trúc-triển-khai)
3. [Chuẩn bị và giữ source clean](#3-chuẩn-bị-và-giữ-source-clean)
4. [Tạo secret và certificate](#4-tạo-secret-và-certificate)
5. [Thiết lập environment và compose.sh](#5-thiết-lập-environment-và-composesh)
6. [Build image và từng Dockerfile](#6-build-image-và-từng-dockerfile)
7. [entrypoint.py làm gì khi container chạy](#7-entrypointpy-làm-gì-khi-container-chạy)
8. [Giải thích compose.yaml](#8-giải-thích-composeyaml)
9. [Khởi động và xác minh](#9-khởi-động-và-xác-minh)
10. [Luồng request thực tế](#10-luồng-request-thực-tế)
11. [Sửa cấu hình, rebuild và quản lý dữ liệu](#11-sửa-cấu-hình-rebuild-và-quản-lý-dữ-liệu)
12. [Các lỗi đã gặp và cách xử lý](#12-các-lỗi-đã-gặp-và-cách-xử-lý)

## 1. Căn cứ từ docs và phạm vi

Mình đọc hai tài liệu chính trong `docs-master` nằm cạnh repo:

| Tài liệu | Phần dùng khi triển khai |
|---|---|
| [EG-LDVS local development guide](../../docs-master/Projects/MEP/EdgeGallery本地开发验证服务说明书.md) | Phần triển khai, khoảng dòng 1624–2005: Docker, OpenSSL, build MEPServer/MEPAuth, Kong 2.0.4-alpine, PostgreSQL 12.3, certificate, AK/SK và RSA JWT |
| [MEP Features](../../docs-master/Projects/MEP/MEP_Features.md) | Phần DNS, khoảng dòng 171–195: tham số `-port`, `-managementPort`, `-loadBalance`, `-forwarder`; mô tả healthcheck |

[Installer Guide](../../docs-master/Installer%20Guide/README-en.md) dẫn sang repo installer/Ansible bên ngoài; bản docs hiện có không kèm bộ installer đó.

Hướng dẫn EG-LDVS cũ mô tả bốn thành phần chính. Source hiện tại chứa **năm chương trình Go**:

- `mepserver`: API Mp1/Mm5, quản lý service, DNS/traffic configuration.
- `mepauth`: xác thực AK/SK, phát JWT, cấu hình gateway.
- `dns-server`: quản lý record qua REST và trả lời DNS query.
- `healthcheck`: kiểm tra health ở edge.
- `healthcheck-m`: điều phối kiểm tra health từ center.

Vì mục tiêu là chạy đủ service của repo, Compose bao gồm cả năm chương trình này và các dependency cần thiết. **MEP-Agent, LCM, Inventory không có source trong repo này**, nên không tự thêm container giả để thay thế chúng.

Một số lựa chọn khác docs gốc được thực hiện có chủ đích:

| Hướng dẫn gốc | Bộ local này | Lý do |
|---|---|---|
| Các lệnh `docker run` riêng lẻ | Docker Compose | Gom network, secret, volume và thứ tự khởi động vào một cấu hình có thể chạy lại |
| Dockerfile upstream dùng registry EdgeGallery | Dockerfile riêng, giữ Go 1.14.2; runtime Alpine 3.20 | Build được source cũ mà không sửa Dockerfile upstream |
| Cấu hình HTTPS ở nhiều thành phần | HTTPS ở Kong, HTTP trong mạng Docker | Đơn giản hóa cấu hình backend local; vẫn test certificate và JWT ở đường vào |
| Cổng theo tài liệu cũ | Cổng host riêng 28xxx/33xxx | Tránh trùng với lab trước và các phần mềm khác |
| Thiết lập user/thư mục hệ thống trên host | UID 166 trong image, named volume | Không tạo user hệ thống hoặc ghi dữ liệu vào `/data` của host |

Đây là lab local, không phải tái tạo nguyên trạng môi trường Kubernetes hoặc TLS toàn tuyến của EdgeGallery.

## 2. Kiến trúc triển khai

```mermaid
flowchart LR
    P[Postman hoặc smoke.py] -->|HTTPS localhost:28443| K[Kong]
    K -->|HTTP 8090: token| A[MEPAuth]
    K -->|HTTP 8088: Mp1| M[MEPServer]
    A -->|Admin API 8001| K
    A --> DB[(PostgreSQL)]
    K --> DB
    M --> ET[(Embedded etcd trong volume MEP)]
    M -->|REST 8080| D[DNS server]
    M -->|UDP 123| N[Chrony NTP]
    K -->|http-log| X[Nginx mep-mm5]
    X --> M
    M --> ES[(Elasticsearch)]
    H[healthcheck edge] --> X
    H -.-> L[LCM bên ngoài]
    C[healthcheck center] -.-> I[Inventory bên ngoài]
    C -.-> H
```

Có **10 container chạy lâu dài và 1 job migration**. Nginx `mep-mm5` là proxy tương thích hostname, không phải một implementation Mm5 khác: handler Mm5 nằm trong MEPServer.

Phân biệt ba nhóm cổng:

- **Cổng host**: Postman/curl trên máy dùng, ví dụ `127.0.0.1:28443`.
- **Cổng container**: service gọi nhau trong Docker, ví dụ `mepserver:8088`.
- **DNS của Docker**: phân giải tên container/service; khác DNS server của MEP phục vụ record ứng dụng.

Ví dụ MEPAuth gọi `mepserver:8088`, không gọi `localhost:28088`. `localhost` bên trong MEPAuth là chính container MEPAuth.

## 3. Chuẩn bị và giữ source clean

### Bước 1 — Xác định đúng repo

```bash
cd /home/msi/Documents/mec/edge_gallery/mep-master
pwd
```

Thư mục triển khai có vai trò như sau:

```text
mep-master/
├── mepserver/                         # source gốc
├── mepauth/
├── dns-server/
├── healthcheck/
├── healthcheck-m/
├── kong-plugin/
└── mep-local/
    ├── compose.yaml                  # topology và cấu hình container
    ├── compose.sh                    # wrapper chọn .env và Docker CLI config
    ├── .env.example                  # giá trị tham khảo, không chứa secret thật
    ├── .env                          # lựa chọn local: cổng, image, endpoint
    ├── Dockerfile.go                 # build 5 module Go
    ├── Dockerfile.kong               # thêm plugin vào Kong
    ├── Dockerfile.ntp                # image Chrony
    ├── Dockerfile.*.dockerignore     # giới hạn build context
    ├── entrypoint.py                 # cấu hình runtime trước khi chạy binary
    ├── prepare.py                    # tạo credential/certificate một lần
    ├── patches/                      # diff chỉ áp dụng lên bản sao lúc build
    ├── secrets/                      # dữ liệu sinh ra, không đưa vào git/image
    ├── mm5.conf                      # Nginx chuyển tiếp vào MEPServer
    ├── chrony.conf                   # nguồn và cách phục vụ NTP
    ├── smoke.py                      # kiểm thử luồng chính
    ├── source-baseline.sha256.json   # hash của source trước triển khai
    └── verify-source.py              # phát hiện thay đổi ngoài mep-local
```

### Bước 2 — Kiểm tra công cụ

```bash
docker version
docker compose version
python3 --version
openssl version
```

Go chạy trong Docker builder nên host không cần cài Go. Build cần mạng tải image và Go module. NTP cần truy cập upstream UDP/123.

Máy này có symlink `~/.docker/cli-plugins/docker-buildx` bị hỏng. Thay vì sửa cấu hình toàn cục, mình tạo `mep-local/.docker-cli/config.json`:

```json
{"cliPluginsExtraDirs": ["/usr/libexec/docker/cli-plugins"]}
```

`compose.sh` tự chọn thư mục này nếu file tồn tại. Nếu triển khai trên máy khác và Docker hoạt động bình thường, không cần tạo file này. Đường dẫn plugin phải khớp máy thực tế.

### Bước 3 — Ghi nhận và bảo toàn source

Trước triển khai đã lưu hash SHA-256 của 197 file gốc. Chạy kiểm tra:

```bash
python3 mep-local/verify-source.py
```

Kết quả lúc hoàn thành:

```text
PASS: 197 original files unchanged; additions confined to mep-local/.
```

Ba patch trong [SOURCE-CHANGES.md](SOURCE-CHANGES.md) là phần thay đổi trên **bản source được copy vào build stage**:

| File upstream | Điều chỉnh | Vì sao cần |
|---|---|---|
| `mepserver/common/util/meputil.go` | Chấp nhận hostname qua `MEPAUTH_HOST` và giữ hostname trong URL | Gốc cần IP Kubernetes; URL Mm5 được cache từ lúc startup. Giữ hostname tránh phụ thuộc IP và việc MEPAuth đã start hay chưa |
| `healthcheck/controllers/edgeHealth.go` | Đọc thêm `MEP_HEALTH_URL`, `LCM_HEALTH_URL` | Thay địa chỉ HTTPS/NodePort hardcode bằng endpoint phù hợp Docker |
| `healthcheck-m/controllers/run.go` | Đọc thêm `INVENTORY_URL` | Có thể trỏ Inventory thật ở ngoài stack |

Không copy source đã sửa của lab cũ đè lên repo clean. Muốn xem từng dòng thay đổi, mở các file `.patch`.

## 4. Tạo secret và certificate

### Bước 4 — Chạy prepare.py

```bash
python3 mep-local/prepare.py
```

Script dùng thư viện `secrets` và `uuid` của Python để sinh dữ liệu riêng cho stack mới:

| Trường/file | Công dụng |
|---|---|
| `app_id` | UUID của ứng dụng bootstrap |
| `ak`, `sk` | AK 20 ký tự, SK 64 ký tự, dùng ký request lấy token |
| `root_key` | Thành phần khóa dùng bởi MEPServer |
| `auth_root_key` | Thành phần khóa dùng bởi MEPAuth |
| `tls_password` | Biến TLS_KEY mà quá trình khởi tạo MEPServer sử dụng |
| `jwt_password` | Giải mã private key RSA của MEPAuth |
| `db_password` | Mật khẩu PostgreSQL, dùng chung cho cấu hình lab Kong/MEPAuth |
| `jwt_publickey` | Public key RSA JWT |
| `jwt_encrypted_privatekey` | Private key RSA 2048 bit, mã hóa bằng AES-256 |
| `gateway.crt`, `gateway.key` | Certificate tự ký và private key riêng cho HTTPS gateway |

`bootstrap.json` chứa các giá trị bootstrap; `postgres_password` tách riêng để PostgreSQL/Kong đọc bằng secret file.

**JWT key và HTTPS key là hai cặp khóa khác nhau.** JWT key ký token; HTTPS key bảo vệ kết nối TLS. Không dùng lẫn `gateway.key` với `jwt_encrypted_privatekey`.

### Vì sao dùng openssl genrsa -traditional?

Source MEPAuth cũ dùng cách đọc encrypted PEM tương thích định dạng RSA truyền thống. OpenSSL 3 có thể sinh định dạng khác nếu dùng mặc định. Vì vậy `prepare.py` chỉ rõ:

```text
openssl genrsa -traditional -aes256 ... 2048
```

Mật khẩu được truyền qua file tạm với `-passout file:...`/`-passin file:...`, không đặt giá trị mật khẩu thật trong command line. File mật khẩu tạm được xóa sau khi xuất public key.

Certificate HTTPS tự ký có thời hạn **365 ngày**, SAN gồm `localhost`, `edgegallery`, `127.0.0.1`. Truy cập bằng hostname/IP khác sẽ không khớp certificate này.
Private key gateway không mã hóa để Kong khởi động tự động không hỏi passphrase; file được cấp qua secret mount.

### Quyền file và khả năng chạy lại

Script tạo thư mục tạm dưới `mep-local`, hoàn tất toàn bộ file rồi rename thành `secrets`:

- Thư mục secrets có quyền 0700.
- Các file có quyền 0444 để UID 166 trong container đọc được bind-mounted secret; trên host quyền thư mục cha giới hạn việc truy cập.
- Nếu `secrets` đã có và đủ sáu file cần thiết, script giữ nguyên.
- Nếu secrets không đầy đủ, script dừng thay vì tự sinh khóa mới không khớp dữ liệu cũ.

Đây là Compose secret lấy từ file local, không phải hệ thống quản lý khóa mã hóa tập trung. Giữ thư mục secrets cùng backup database/volume. Không xóa secrets rồi chạy prepare lại trên cùng dữ liệu đã mã hóa.

## 5. Thiết lập environment và compose.sh

### Bước 5 — Tạo .env

```bash
cp -n mep-local/.env.example mep-local/.env
```

`-n` tránh ghi đè file cấu hình đang có. `.env` cung cấp giá trị cho `${VARIABLE:-fallback}` trong Compose; nó không tự động trở thành toàn bộ environment của mọi container. Chỉ những giá trị được tham chiếu trong `environment`, `build.args`, `ports`… mới có tác dụng tương ứng.

Các cổng trong file `.env.example` hiện tại:

| Biến | Cổng host | Cổng trong container |
|---|---:|---:|
| KONG_TLS_PORT | 28443 | 8443 |
| KONG_PROXY_PORT | 28000 | 8000 |
| KONG_ADMIN_PORT | 28001 | 8001 |
| MEP_PORT | 28088 | 8088 |
| MEPAUTH_PORT | 28090 | 8090 |
| DNS_API_PORT | 28080 | 8080 |
| DNS_PORT | 28053/UDP | 8053/UDP |
| EDGE_HEALTH_PORT | 33759 | 32759 |
| CENTER_HEALTH_PORT | 33757 | 9529 |

Ví dụ:

```yaml
ports:
  - "127.0.0.1:${MEP_PORT:-18088}:8088"
```

Dù fallback trong YAML là 18088, với `.env` hiện tại giá trị thực là **28088**. `127.0.0.1` chỉ cho truy cập qua loopback của host. Docker network nội bộ vẫn gọi cổng 8088.

Image mirror trong `.env.example` giúp truy cập các tag upstream đã chọn. Đây không phải một bản nâng cấp Kong/PostgreSQL; Kong vẫn 2.0.4 và PostgreSQL vẫn 12.3. Tag trong file không phải cơ chế khóa digest bất biến.

### compose.sh giải quyết điều gì?

[compose.sh](compose.sh) thực hiện theo thứ tự:

1. `set -eu`: dừng khi lệnh lỗi hoặc dùng biến chưa đặt không có xử lý mặc định.
2. Tìm đường dẫn của chính script bằng `dirname "$0"`, chuyển vào `mep-local`.
3. Nếu có `.docker-cli/config.json`, dùng Docker CLI config riêng; có thể override bằng `MEP_DOCKER_CONFIG`.
4. Gọi `docker compose --env-file .env` với toàn bộ tham số người dùng truyền vào. `MEP_ENV_FILE` có thể chỉ định file khác; đường dẫn tương đối được hiểu từ `mep-local`.
5. `exec` thay tiến trình wrapper bằng Docker CLI, giữ tín hiệu và exit code của lệnh thật.

Vì script chuyển thư mục trước, `sh mep-local/compose.sh up -d` tìm đúng `compose.yaml` và `.env`. Không cần tự đặt hàng loạt biến vào shell.

## 6. Build image và từng Dockerfile

### Bước 6 — Kiểm tra Compose trước khi build

```bash
sh mep-local/compose.sh config --quiet
```

Lệnh kiểm tra cú pháp và nội suy biến; **không kiểm tra service đã chạy đúng**. `--quiet` cũng tránh in cả cấu hình ra terminal khi không cần.

### Bước 7 — Build

```bash
sh mep-local/compose.sh build
```

Trong mỗi khai báo build:

```yaml
build:
  context: ..
  dockerfile: mep-local/Dockerfile.go
  args:
    MODULE: mepserver
```

`context: ..` lấy repo `mep-master` làm build context, vì Compose nằm trong `mep-local`. Nhờ đó Dockerfile có thể `COPY mepserver/` hoặc `COPY kong-plugin/`. `dockerfile` tính từ build context. `MODULE` chọn chương trình Go; `MEP_MODULE` là biến runtime khác, được giải thích ở phần 7.

### 6.1 Dockerfile.go — stage patched-source

```dockerfile
ARG GO_IMAGE=golang:1.14.2
ARG ALPINE_IMAGE=alpine:3.20
FROM ${ALPINE_IMAGE} AS patched-source
ARG MODULE
RUN apk add --no-cache patch
WORKDIR /src
COPY ${MODULE}/ ./
COPY mep-local/patches/ /patches/
RUN if [ -f "/patches/${MODULE}.patch" ]; then patch --batch --fuzz=0 -p2 < "/patches/${MODULE}.patch"; fi
```

- `ARG` trước `FROM` cho phép chọn base image qua build args.
- Stage riêng dùng Alpine có công cụ `patch`; không phải cài thêm công cụ vào host hoặc sửa source gốc.
- `WORKDIR /src` đặt thư mục thao tác. `COPY ${MODULE}/ ./` copy nội dung module, không giữ thư mục tên module bao ngoài.
- Nếu module có patch cùng tên, apply patch; MEPAuth và DNS không có patch nên bỏ qua.
- `-p2` bỏ hai thành phần đầu của đường dẫn trong diff. Ví dụ `a/mepserver/common/util/meputil.go` thành `common/util/meputil.go`, đúng vị trí trong `/src`.
- `--batch` tránh đợi câu hỏi tương tác. `--fuzz=0` không cho patch bỏ qua các dòng context để cố ghép vào source khác; patch không áp dụng được thì build fail. Công cụ vẫn có thể tìm hunk ở vị trí khác nếu context khớp, nên baseline là kiểm tra riêng.

Ban đầu áp dụng patch ngay trong Go builder bị lỗi `patch: not found`. Tách stage này là cách đã dùng để giải quyết, không phụ thuộc apt repository cũ trong Go image.

### 6.2 Dockerfile.go — stage build

```dockerfile
FROM ${GO_IMAGE} AS build
ARG MODULE
ENV GO111MODULE=on GOPROXY=https://proxy.golang.org,direct
WORKDIR /src
COPY ${MODULE}/go.mod ${MODULE}/go.sum ./
RUN --mount=type=cache,target=/go/pkg/mod go mod download
COPY --from=patched-source /src/ ./
RUN --mount=type=cache,target=/go/pkg/mod \
    --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 go build -o /out/app . && mkdir -p /src/conf /src/views
```

- Giữ Go 1.14.2 theo Dockerfile upstream để giảm sai khác compiler/dependency với source cũ.
- `ARG MODULE` phải khai báo lại trong stage nơi sử dụng.
- Bật Go modules, tải module từ proxy và dùng direct theo hành vi fallback của Go.
- Copy go.mod/go.sum và download trước khi copy toàn bộ source: sửa code ứng dụng không buộc tải lại dependency nếu module files không đổi.
- Cache mount giữ cache dependency/compiler trên builder giữa các lần build; nó không được copy vào runtime image.
- Source dùng để compile là kết quả của `patched-source`, không phải source đã chỉnh sửa trên host.
- `CGO_ENABLED=0` tạo binary không cần C toolchain/library của builder khi chạy trên Alpine. Đây là lựa chọn build khác upstream vốn có static PIE flags; không tuyên bố hai binary tương đương về mọi thuộc tính build.
- Binary chung tên `/out/app` giúp dùng cùng Dockerfile/entrypoint cho năm module.
- `mkdir -p ...conf ...views` đảm bảo lệnh COPY sau đó hợp lệ cả với module không có một trong hai thư mục.

### 6.3 Dockerfile.go — stage runtime

```dockerfile
FROM ${ALPINE_IMAGE}
RUN apk add --no-cache python3 curl ca-certificates \
    && mkdir -p /usr/mep /opt/mep/conf \
    && chown 166:166 /usr/mep
COPY --from=build /out/app /opt/mep/app
COPY --from=build /src/conf/ /opt/mep/conf/
COPY --from=build /src/views/ /usr/mep/views/
COPY mep-local/entrypoint.py /opt/mep/entrypoint.py
WORKDIR /usr/mep
USER 166:166
ENTRYPOINT ["python3", "/opt/mep/entrypoint.py"]
```

Runtime chỉ lấy binary, template config và tài nguyên cần chạy. Go compiler, module cache và công cụ patch không đi vào image cuối.

| Thành phần | Vì sao có |
|---|---|
| Python 3 | Chạy entrypoint cấu hình theo module; không phải runtime của chương trình Go |
| curl | HTTP healthcheck và chẩn đoán |
| ca-certificates | CA hệ thống cho công cụ HTTPS; trust.cer của MEP vẫn cần mount riêng |
| `/opt/mep` | Binary/template trong image, không bị volume `/usr/mep` che khuất |
| `/usr/mep` | Working directory và nơi chương trình ghi config/data/keys/log |
| UID/GID 166 | Chạy binary không dùng root; dùng numeric UID, không cần tạo user host |

Named volume mới gắn vào `/usr/mep` được Docker khởi tạo từ nội dung/quyền có sẵn trong image. Nếu thay bằng bind mount thủ công, host directory phải có quyền phù hợp với UID 166.

`ENTRYPOINT` nhận thêm `command` từ Compose làm đối số. Vì vậy các flag DNS sẽ đi qua Python tới binary DNS; chúng không thay thế hoàn toàn entrypoint.

### 6.4 Dockerfile.kong

```dockerfile
ARG KONG_IMAGE=kong:2.0.4-alpine
FROM ${KONG_IMAGE}
USER root
COPY kong-plugin/appid-header/ /usr/local/share/lua/5.1/kong/plugins/appid-header/
USER kong
```

Kong 2.0.4 khớp phiên bản hướng dẫn và plugin Lua cũ của repo. Plugin dùng API đời cũ như `kong.plugins.base_plugin`, nên không tự thay base image bằng Kong mới nhất.

Chuyển sang root ở bước build để copy plugin vào thư mục Lua của Kong, sau đó trả về user `kong` cho runtime. MEPAuth sẽ cấu hình route/plugin qua Admin API khi khởi động; Dockerfile không chứa sẵn danh sách ứng dụng.

### 6.5 Dockerfile.ntp và chrony.conf

```dockerfile
ARG ALPINE_IMAGE=alpine:3.20
FROM ${ALPINE_IMAGE}
RUN apk add --no-cache chrony
COPY mep-local/chrony.conf /etc/chrony/chrony.conf
CMD ["chronyd", "-d", "-x", "-f", "/etc/chrony/chrony.conf"]
```

- `-d`: chạy foreground và log ra terminal để Docker quản lý.
- `-x`: không chỉnh đồng hồ kernel của host. Chrony vẫn ước lượng offset và phục vụ thời gian NTP.
- `-f`: dùng file cấu hình đã copy.
- Không cần `privileged` hay `SYS_TIME`.

Trong [chrony.conf](chrony.conf): `pool pool.ntp.org iburst maxsources 4` lấy nguồn NTP thực; `allow` cho phép client trong mạng container hỏi giờ. Cổng UDP 123 không publish ra host. Drift/pid file đặt trong filesystem của container; không có volume riêng cho Chrony.

Không cấu hình `local stratum` để giả một nguồn đồng bộ. Mạng chặn upstream NTP thì health phải phản ánh điều đó.

### 6.6 Dockerfile-specific .dockerignore

Mỗi Dockerfile có file `.dockerignore` cùng prefix. Các file này bắt đầu bằng `**` rồi mở lại source của module, plugin và các file triển khai cần copy.

Điều này cho phép build từ repo root nhưng không gửi `mep-local/secrets`, `.env`, tài liệu hoặc baseline vào build context. Các ignore này không loại nhầm `healthcheck/data`, vì đó là source Go, không phải database runtime.

## 7. entrypoint.py làm gì khi container chạy

Đây là bước **runtime**, sau khi image đã build xong. Script đọc `MEP_MODULE` để biết đang khởi động module nào.

### Các bước chung

1. Đặt umask 027 cho file được tạo trong container.
2. Tạo `conf`, `log`, `data`, `ssl`, `keys`, `cprop`, `sprop`, `wprop`, `wnprop`, `mprop` nếu chưa có.
3. Copy template từ `/opt/mep/conf` vào `/usr/mep/conf` bằng `dirs_exist_ok=True`.
4. Thay giá trị trong app.conf theo module. Nếu key chưa có, thêm vào đầu file để thuộc phần global trước các section `[prod]`/`[dev]`.
5. Đọc secret, sinh file bootstrap/runtime cần thiết.
6. `os.execv` thay Python bằng binary Go và truyền tiếp argument từ Compose.

Do template/config được áp dụng lại mỗi lần start, sửa app.conf trực tiếp trong container có thể bị ghi đè. Thay đổi lâu dài phải thực hiện trong bộ cấu hình local và rebuild/recreate phù hợp.

### Nhánh MEPServer

- Copy `/run/secrets/gateway_cert` sang `/usr/mep/ssl/trust.cer`.
- Nghe tất cả interface của container, HTTP 8088; `http_protocol=http`, `ssl_enabled=false`, `ssl_mode=0`.
- Gọi Kong Admin tại `kong-service:8001`.
- Ghi `conf/mep/config.yaml`: DNS agent `all`, endpoint `dns-server:8080`, dataplane `none`.
- Đặt ROOT_KEY/TLS_KEY từ bootstrap trước khi exec binary.

Certificate vẫn cần dù backend HTTP: notification handler gọi TLSConfig trong quá trình khởi tạo. Thiếu trust.cer khiến handler không đăng ký được. Mount certificate giải quyết cấu hình đầu vào mà không sửa logic TLS/notification trong Go.

`dnsAgent.type=all` cho phép xử lý qua DNS agent local và dataplane; dataplane `none` chỉ có implementation ghi nhận thao tác, không điều khiển UPF. DNS REST/UDP vẫn là service thật.

### Nhánh MEPAuth

- Bật HTTP 8090, tắt HTTPS listener riêng, cấu hình protocol backend là HTTP.
- Cấu hình PostgreSQL `postgres-db:5432`, database/user `kong`, password từ bootstrap.
- Cấu hình Kong Admin và MEPServer bằng service name.
- Tạo `mprop/mepauth.properties` với KEY_COMPONENT, JWT_PRIVATE_KEY, APP_INST_ID, ACCESS_KEY, SECRET_KEY.
- Copy JWT public/private keys từ secret mount vào `/usr/mep/keys`.

Ứng dụng có thể tiêu thụ/xóa nội dung properties sau khởi tạo. Vì đó là **bản sinh ra trong volume**, secret gốc bên host vẫn còn để recreate container.

### Các module khác

| Module | Thao tác |
|---|---|
| healthcheck | Nghe 32759, runmode prod; nếu LOCAL_IP trống thì suy ra IP container |
| healthcheck-m | Nghe 9529, runmode prod |
| dns-server | Dùng argument CLI từ Compose; không cần bootstrap AK/SK |

`build.args.MODULE` quyết định code nào nằm trong image. `environment.MEP_MODULE` quyết định nhánh cấu hình khi image chạy. Hai giá trị phải khớp.

## 8. Giải thích compose.yaml

File thực tế: [compose.yaml](compose.yaml). Phần này giải thích toàn bộ các nhóm cấu hình đang được dùng.

### 8.1 Tên project và cấu hình dùng chung

```yaml
name: mep-local

x-app: &app
  restart: unless-stopped
  cap_drop: [ALL]
  security_opt: [no-new-privileges:true]
  networks: [mep]
```

Tên project tạo namespace cho container, network và named volume, ví dụ `mep-local_mep`, `mep-local_mepserver-data`. Nó tách bộ triển khai này khỏi lab cũ, nhưng không tự tránh xung đột cổng host; vì vậy còn phải dùng port riêng trong `.env`.

`x-app` là extension field của Compose, không phải service. `&app` đặt YAML anchor; `<<: *app` merge cấu hình đó vào mỗi service Go:

- `restart: unless-stopped`: Docker có thể chạy lại khi process thoát; việc người dùng chủ động dừng được tôn trọng. Nó **không tự restart chỉ vì healthcheck chuyển unhealthy**.
- `cap_drop: [ALL]`: bỏ Linux capabilities bổ sung. Các chương trình Go nghe cổng trên 1024 nên không cần quyền bind port đặc biệt.
- `no-new-privileges`: process con không được nâng quyền qua cơ chế như setuid.
- `networks: [mep]`: tham gia mạng chung.

Kong, PostgreSQL, Nginx, Elasticsearch, Chrony có khai báo riêng thay vì merge `x-app`, vì image gốc có entrypoint/quyền runtime khác nhau.

`x-go-build-args` gom GO_IMAGE và ALPINE_IMAGE. Những giá trị này truyền cho build, không phải password hay cấu hình runtime.

### 8.2 Healthcheck dùng chung

```yaml
x-probe: &probe
  interval: 10s
  timeout: 5s
  retries: 12
  start_period: 30s
```

Docker chạy probe định kỳ 10 giây, mỗi probe tối đa 5 giây. `retries` là số lỗi liên tiếp để đánh dấu unhealthy; `start_period` cho ứng dụng thời gian khởi tạo trước khi lỗi probe bị tính theo cơ chế này. Probe thành công có thể đưa container sang healthy trước khi hết start_period.

- `CMD`: chạy chương trình trực tiếp với các argument trong danh sách.
- `CMD-SHELL`: chạy qua shell để dùng pipe, redirect hoặc biểu thức shell.
- `depends_on: condition: service_healthy`: chờ probe dependency pass trước lúc khởi động service phụ thuộc.
- `service_completed_successfully`: chờ job kết thúc với exit code 0.

Các điều kiện này hỗ trợ thứ tự startup. Chúng không đảm bảo mọi dependency luôn khỏe trong suốt thời gian chạy và không thay cơ chế retry trong ứng dụng.

### 8.3 postgres-db

Dùng image PostgreSQL 12.3, khớp docs. `POSTGRES_DB=kong`, `POSTGRES_USER=kong` tạo database/user cho lab; Kong và MEPAuth cùng kết nối database này.

`POSTGRES_PASSWORD_FILE=/run/secrets/postgres_password` để entrypoint PostgreSQL đọc password từ file. `secrets: [postgres_password]` thực sự cấp file đó cho container; chỉ khai báo secret ở cuối Compose chưa đủ nếu service không tham chiếu nó.

Volume `postgres-data:/var/lib/postgresql/data` giữ DB khi recreate. Các biến khởi tạo POSTGRES_* chủ yếu áp dụng lúc data directory còn mới; đổi password file sau đó không tự đổi password trong database đã tồn tại.

Không publish cổng 5432: hai service truy cập qua `postgres-db:5432` trên mạng Docker. Probe `pg_isready -U kong -d kong` kiểm tra PostgreSQL nhận kết nối; đây chưa phải kiểm thử schema của ứng dụng.

### 8.4 kong-migrations

Đây là **job**, không phải server cần chạy mãi. Nó dùng cùng image `mep-local-kong:local` với Kong runtime và đợi PostgreSQL healthy.

Lệnh shell:

```sh
export KONG_PG_PASSWORD="$(cat /run/secrets/postgres_password)"
if kong migrations list; then
  kong migrations up
  kong migrations finish
else
  kong migrations bootstrap
fi
```

Ý định là bootstrap DB mới, hoặc chạy migration còn thiếu trên DB đã có. Nếu DB kết nối lỗi, cần đọc log thật; không mặc định mọi lỗi ở `migrations list` nghĩa là database trống.

Trong YAML, cú pháp là `$$(cat ...)`, không phải `$(cat ...)`: `$$` giữ dấu `$` để shell **trong container** xử lý thay vì Compose nội suy trước. `/bin/sh -ec` chạy command string và dừng khi lệnh lỗi theo quy tắc shell. Password không được nhúng thành literal trong Compose.

`environment: &kong-env` đặt anchor cấu hình DB; Kong runtime dùng lại để hai container kết nối cùng một database.

Kết quả đúng của job là **Exited (0)**. Không cấu hình restart liên tục cho job này.

### 8.5 kong-service

Kong chỉ start sau khi migration thành công. Command đọc password từ secret rồi `exec /docker-entrypoint.sh kong docker-start` để giữ cách khởi động của image gốc.

| Cấu hình | Ý nghĩa và lý do |
|---|---|
| KONG_DATABASE=postgres | Sử dụng DB-backed mode; MEPAuth/MEPServer tạo route/service/plugin bằng Admin API |
| KONG_PLUGINS=bundled,appid-header | Bật plugin mặc định và plugin custom đã copy vào image |
| KONG_ADMIN_LISTEN=0.0.0.0:8001 | Backend có thể gọi Admin API trong mạng Docker |
| KONG_PROXY_LISTEN | HTTP 8000 và HTTPS 8443 cùng được bật cho lab |
| KONG_SSL_CERT / KEY | Trỏ vào secret certificate/private key do prepare.py tạo |
| Các biến ACCESS_LOG/ERROR_LOG | Gửi log ra stdout/stderr để `compose logs` đọc được |
| Alias mep-api-gw.mep | Khớp hostname gateway mà source dùng khi dựng endpoint service |

Ở host, HTTPS publish 28443, HTTP 28000, Admin 28001. HTTP tồn tại để chẩn đoán; smoke chính dùng HTTPS có xác minh certificate.

Ba biến DNS cache:

```yaml
KONG_DNS_VALID_TTL: "5"
KONG_DNS_STALE_TTL: "0"
KONG_DNS_NOT_FOUND_TTL: "1"
```

Mục đích là giới hạn thời gian Kong giữ IP cũ khi backend recreate, không dùng stale record và không giữ lâu kết quả không tìm thấy tên. Điều này giảm lỗi 502 sau đổi IP; không bảo đảm không có khoảng gián đoạn nào trong lúc backend đang restart.

Probe `kong health` kiểm tra tiến trình Kong. Nó không xác nhận MEPAuth đã tạo xong route hay JWT đăng nhập thành công; bước smoke mới kiểm tra điều đó.

### 8.6 mep-elasticsearch

MEPServer dùng Elasticsearch cho HTTP-log/governance; code dùng hostname `mep-elasticsearch:9200`. Vì vậy tên service này có ý nghĩa tích hợp, không chỉ là nhãn tùy ý.

- Image 7.9.0 cùng major với Elasticsearch client v7 của source.
- `discovery.type=single-node`: một node phục vụ lab, không dựng cluster nhiều node.
- `xpack.security.enabled=false`: client source kết nối HTTP không có auth Elasticsearch; service chỉ nằm trong Docker network, không publish ra host.
- `ES_JAVA_OPTS=-Xms512m -Xmx512m`: cố định JVM heap 512 MiB cho lab. Đây **không phải giới hạn tổng RAM** của container.
- `node.store.allow_mmap=false`: tránh yêu cầu chỉnh `vm.max_map_count` toàn host cho trường hợp lab nhỏ này.
- Volume `elasticsearch-data` giữ index khi recreate.
- Probe chờ cluster đạt ít nhất yellow. Single node có thể yellow do replica chưa có node khác để đặt; không buộc green để startup.

MEPServer phụ thuộc Elasticsearch healthy vì khởi tạo client/index ngay khi start. Nếu MEP khởi động trước Elasticsearch, một process đang nghe HTTP vẫn có thể thiếu chức năng logging.

### 8.7 dns-server

Build bằng `Dockerfile.go` với MODULE=dns-server. Các argument theo docs DNS:

```yaml
command:
  - -port=8053
  - -managementPort=8080
  - -loadBalance
  - -forwarder=${DNS_FORWARDER:-1.1.1.1}
```

- DNS query nghe UDP 8053 để chạy với UID 166 và không cần đặc quyền bind port 53.
- REST quản lý record nghe TCP 8080.
- `-loadBalance` cho phép xáo trộn thứ tự IP khi record có nhiều địa chỉ.
- `-forwarder` chỉ định DNS upstream cho các query cần forward; không phải DNS resolver `127.0.0.11` của Docker.
- Publish cả DNS UDP 28053 và REST TCP 28080 để test từ host.
- Volume `dns-data:/usr/mep` giữ backend store theo working directory của DNS.

HTTP `/health` chỉ xác nhận API còn đáp ứng. Smoke có bước UDP thật để chắc chắn record REST vừa thêm được phân giải.

### 8.8 mep-ntp

Build bằng Dockerfile.ntp. MEP sử dụng nguồn NTP nội bộ; source timing có địa chỉ `mep-ntp`. Không publish NTP ra host vì client chính là MEPServer trong cùng network.

Probe:

```sh
chronyc tracking | grep -q 'Leap status.*Normal'
```

Kiểm tra trạng thái đồng bộ, không chỉ process chronyd tồn tại. `start_period=60s` cho phép nguồn upstream có thời gian ổn định. MEPServer không `depends_on` NTP healthy trong Compose hiện tại; MEP có thể chạy trong khi NTP chưa sync, lúc đó timing chưa chắc trả TRACEABLE. Smoke timing là bước xác nhận bổ sung.

### 8.9 mepserver

Build từ MODULE=mepserver, dùng patch hostname MEPAuth trong build stage.

| Environment | Công dụng |
|---|---|
| MEP_MODULE=mepserver | Chọn nhánh entrypoint |
| DNS_SERVER_HOST/PORT | DNS management endpoint `dns-server:8080` |
| MEPAUTH_HOST=mepauth | Hostname backend auth qua patch |
| MEPAUTH_SERVICE_PORT=8090 | Cổng auth bên trong Docker |
| MEPSERVER_CERT_DOMAIN_NAME=edgegallery | Tên miền cho các đoạn cấu hình TLS của source |

Secrets gồm bootstrap và gateway_cert. Volume `mepserver-data:/usr/mep` giữ embedded etcd, vật liệu khóa và các file runtime. Repo dùng embedded etcd nên không khai báo một container etcd riêng; PostgreSQL không thay vai trò registry của etcd.

MEPServer đợi DNS, Kong và Elasticsearch healthy. Nó **không đợi MEPAuth** để tránh vòng phụ thuộc:

```text
MEPServer → Mm5 proxy → MEPAuth → nếu lại đợi MEPServer thì bị vòng
```

Thực tế dependency startup đi một chiều: MEPServer chạy trước, sau đó proxy, rồi MEPAuth. MEPServer chỉ cần gọi MEPAuth khi có request nghiệp vụ; patch giữ hostname cho phép khởi tạo URL trước khi MEPAuth sẵn sàng.

Cổng direct 28088 phục vụ kiểm tra backend/Mm5. Gọi direct sẽ không đi qua JWT/plugin Kong, nên test gateway authorization phải dùng 28443.

### 8.10 mep-mm5 và mm5.conf

MEPAuth cấu hình http-log destination dùng hostname `mep-mm5.mep`; thay vì patch chỗ hardcode đó, thêm proxy Nginx có alias tương ứng.

```nginx
resolver 127.0.0.11 valid=10s ipv6=off;
server {
    listen 80;
    set $mep_upstream http://mepserver:8088;
    location = /healthcheck { proxy_pass $mep_upstream/health; }
    location / { proxy_pass $mep_upstream; }
}
```

- Resolver là DNS nội bộ Docker; giữ cache 10 giây.
- Upstream được đặt trong biến để Nginx resolve bằng resolver runtime, giảm phụ thuộc IP lúc Nginx start.
- `/healthcheck` được chuyển sang `/health` của MEPServer.
- Các path còn lại, gồm `/mep/service_govern/v1/kong_log`, chuyển tiếp tới MEPServer.
- `mm5.conf` bind-mount read-only vào `/etc/nginx/nginx.conf`, không cần build một image Nginx riêng.
- Không publish port proxy ra host. Kong/healthcheck truy cập nội bộ.
- Probe dùng wget tới `/healthcheck`; vì request đi qua proxy đến MEP, nó kiểm tra được cả forwarding cơ bản.

### 8.11 mepauth

Build MODULE=mepauth, không patch Go source. Entry point sinh cấu hình HTTP và credential từ secret. `SSL_ENABLED=false` giữ môi trường lab nhất quán với runtime app.conf; cấu hình listener cụ thể được entrypoint ghi vào app.conf.

MEPAuth đợi Kong healthy và Mm5 proxy healthy để bắt đầu cấu hình gateway. Khi start, nó kết nối PostgreSQL, khởi tạo credential bootstrap và đăng ký service/route/plugin qua Kong Admin.

Volume `mepauth-data:/usr/mep` giữ vật liệu khóa mã hóa và state runtime. JWT keys luôn được copy từ cùng secrets khi recreate. Nếu thay root key/secret nhưng giữ DB mã hóa cũ, ứng dụng có thể không giải mã được dữ liệu.

Probe `/health` trên 8090 là kiểm tra process. Lấy JWT và gọi Mp1 là bài kiểm tra auth/gateway đầy đủ hơn.

### 8.12 healthcheck

- MODULE/MEP_MODULE cùng là healthcheck.
- `LOCAL_IP` lấy từ EDGE_IP nếu được đặt; nếu trống, entrypoint suy ra IP container.
- `MEP_HEALTH_URL=http://mep-mm5/healthcheck` kiểm tra MEP thật qua proxy.
- `LCM_HEALTH_URL` mặc định gọi `http://lcmcontroller:8094/lcmcontroller/v1/health`; AppLCM nối sẵn vào network MEP với alias `lcmcontroller`. Có thể ghi đè URL nếu LCM chạy nơi khác.
- `host.docker.internal:host-gateway` thêm ánh xạ để cấu hình có thể gọi dịch vụ trên host Linux. Nó không tự khởi động LCM và không sửa mọi URL localhost.
- Nghe cổng nội bộ 32759 vì code gọi peer hardcode port đó; publish ra host là 33759.

Probe Compose dùng `/health-check/v1/edge/action/start` **GET**, chỉ kiểm tra process. Endpoint `/edge/health` có thể 500 khi LCM thiếu, do controller ghi lỗi LCM trước khi thử MEP. Giữ nguyên behavior này, ghi lại trong VALIDATION; không thay endpoint LCM bằng endpoint giả healthy.

Nếu dùng nhiều máy/Inventory thật, EDGE_IP phải là IP mà các peer truy cập được. IP container local mặc định không tự trở thành địa chỉ edge có thể truy cập từ máy khác.

### 8.13 healthcheck-m

- Build MODULE=healthcheck-m; entrypoint giữ HTTP 9529.
- Publish cổng host 33757.
- `INVENTORY_URL` mặc định là `http://inventory:8093`; patch ghép thêm tenant/mechost path. Inventory Compose nối service `inventory` vào network `mep-local_mep` để Docker DNS phân giải tên `inventory`; MEP vẫn có thể khởi động trước Inventory.
- Có host-gateway để kết nối deployment trên host nếu cần.
- Probe `/health-check/v1/center/health` chỉ xác nhận process.

Inventory phải chạy trước khi thử C02, nhưng không bắt buộc để khởi động MEP. Việc healthcheck-m healthy không có nghĩa đã test workflow tenant, lấy danh sách host hoặc voting giữa các edge. Source chỉ nhận `vim == "K8S"` ở nhánh kiểm tra Kubernetes; giá trị `k8s` chữ thường sẽ đi vào nhánh OpenStack.

### 8.14 Network, volume và secrets cuối file

`networks: mep: {}` để Compose tạo network riêng và Docker DNS cho tên service. Inventory Compose gắn service `inventory` vào network `mep-local_mep` sau khi MEP khởi động. Network này không đặt `internal: true`; các container vẫn cần outbound để hỏi DNS/NTP upstream. Không publish port khác với cấm container đi ra Internet.

| Named volume | Mount | Dữ liệu cần giữ |
|---|---|---|
| postgres-data | `/var/lib/postgresql/data` | DB Kong + MEPAuth |
| elasticsearch-data | `/usr/share/elasticsearch/data` | Index governance/http-log |
| dns-data | `/usr/mep` | DNS store và runtime files |
| mepserver-data | `/usr/mep` | Embedded etcd, key components, runtime config/log |
| mepauth-data | `/usr/mep` | Key components, runtime config/log |

Healthcheck/healthcheck-m không có named volume riêng; config runtime được sinh lại từ image. Chrony không giữ drift qua recreate trong cấu hình này.

Các secret cuối file ánh xạ tên logic sang file host. Ví dụ:

```yaml
secrets:
  bootstrap: {file: ./secrets/bootstrap.json}
  gateway_cert: {file: ./secrets/gateway.crt}
```

Service tham chiếu `bootstrap` sẽ thấy `/run/secrets/bootstrap`, không phải `/run/secrets/bootstrap.json`. Script entrypoint dùng tên logic này. Secret và volume phục vụ hai vai trò khác nhau: secret là đầu vào cấu hình/khóa; volume giữ state biến đổi trong quá trình chạy.

## 9. Khởi động và xác minh

### Bước 8 — Khởi động cả stack

```bash
sh mep-local/compose.sh up -d --wait --wait-timeout 240
```

- `up`: tạo hoặc cập nhật network, volume và container theo cấu hình.
- `-d`: chạy nền.
- `--wait`: chờ các service đạt running/healthy theo khai báo; migration được xử lý theo dependency.
- `--wait-timeout 240`: giới hạn chờ 240 giây; timeout cần chẩn đoán, không xóa volume để thử lại ngay.

Dependency startup chính:

```mermaid
flowchart TD
    PG[PostgreSQL healthy] --> MIG[Migration exit 0]
    MIG --> K[Kong healthy]
    K --> M[MEPServer healthy]
    ES[Elasticsearch healthy] --> M
    DNS[DNS healthy] --> M
    M --> MM[Proxy Mm5 healthy]
    MM --> A[MEPAuth]
    K --> A
    MM --> H[Edge healthcheck]
    NTP[Chrony: khởi động độc lập]
    HC[Center healthcheck: khởi động độc lập]
```

Mình đã tải dependency trong lúc build và khởi động DNS/NTP/center trước để tận dụng thời gian chờ. Khi triển khai lại, không cần lặp đúng thao tác song song đó; một lệnh `up` sẽ áp dụng các dependency trong YAML.

### Bước 9 — Kiểm tra trạng thái

```bash
sh mep-local/compose.sh ps -a
```

Kỳ vọng: 10 service healthy, `kong-migrations` Exited (0). `Up` chưa kèm healthy có thể chỉ là process vừa start; `Created` thường đang chờ dependency hoặc chưa start.

### Bước 10 — Kiểm tra endpoint cơ bản

```bash
curl --noproxy '*' -fsS http://127.0.0.1:28088/health
curl --noproxy '*' -fsS http://127.0.0.1:28090/health
curl --noproxy '*' -fsS http://127.0.0.1:28080/health
curl --noproxy '*' --cacert mep-local/secrets/gateway.crt -i \
  https://127.0.0.1:28443/mep/mec_service_mgmt/v1/transports
```

Request cuối chưa có JWT nên **401 là kết quả đúng**. Không dùng `-k` cho bài kiểm tra TLS vì nó bỏ kiểm tra certificate. `--noproxy '*'` tránh proxy môi trường chuyển request local ra bên ngoài.

### Bước 11 — Smoke test luồng chính

```bash
python3 mep-local/smoke.py
```

Script đọc credential bootstrap trên máy, tạo chữ ký SDK-HMAC-SHA256 mới và không in AK/SK/JWT ra terminal. Các bước:

1. Kiểm tra health của MEP, auth, DNS và hai process healthcheck.
2. Gọi Mp1 thiếu token, kỳ vọng 401.
3. Ký POST `/mep/token`, lấy JWT qua HTTPS có certificate verification.
4. Gọi transports, service discovery qua gateway.
5. Tạo service test tên ngẫu nhiên, GET lại, gọi route động Kong, DELETE service đó.
6. Tạo DNS record tên ngẫu nhiên, gửi query UDP thật và kiểm tra A answer, xóa record.
7. Gọi timing/current_time, kỳ vọng `timeSourceStatus=TRACEABLE`.

Các thao tác xóa chỉ nhắm tài nguyên test do script vừa tạo. Nếu cần workflow Inventory thật, script có tùy chọn `--tenant` và `--mecm-token-file`; mặc định nó báo NOT TESTED cho phần này.

Nếu đổi port `.env`, xem `python3 mep-local/smoke.py --help` và truyền endpoint tương ứng; smoke không tự đọc tất cả giá trị port từ `.env`.

### Bước 12 — Kiểm tra log và dependency

```bash
sh mep-local/compose.sh exec -T mep-elasticsearch \
  curl -fsS http://localhost:9200/http-log/_count
sh mep-local/compose.sh exec -T mep-ntp chronyc tracking
python3 mep-local/verify-source.py
```

Index đúng là **http-log**, không phải kong_http_log. Elasticsearch refresh/ghi log là bất đồng bộ nên count có thể chưa tăng ngay tại thời điểm vừa gửi request.

NTP cần Leap status Normal; verify-source xác nhận triển khai chỉ thêm file trong mep-local.

### Bước 13 — Kiểm tra khả năng recreate

Bước này đã được thực hiện khi triển khai, không cần chạy lại mỗi lần đọc tài liệu:

```bash
sh mep-local/compose.sh up -d --no-deps --force-recreate \
  --wait --wait-timeout 180 mepserver mepauth
python3 mep-local/smoke.py
```

`--force-recreate` thay container, không xóa named volume. `--no-deps` giới hạn thao tác vào hai service. Bài kiểm tra xác nhận khởi tạo lại bằng khóa cũ, registry vẫn hoạt động và DNS/service name được dùng đúng. Việc recreate không bảo đảm Docker sẽ cấp IP khác trong mọi lần chạy; cấu hình vẫn được thiết kế để không cache IP cố định trong URL Mm5.

Kết quả ghi tại [VALIDATION.md](VALIDATION.md), gồm cả bài callback tới HTTP receiver tạm và giới hạn chưa kiểm thử. Đây không phải báo cáo tất cả API đều đã pass.

## 10. Luồng request thực tế

### Lấy JWT và gọi Mp1

```text
Postman có appId/AK/SK
  → ký POST /mep/token với timestamp mới
  → Kong chuyển request đến MEPAuth
  → MEPAuth kiểm tra AK/SK và chữ ký, ký JWT bằng RSA private key
  → Postman gửi Authorization: Bearer <token> tới Mp1 qua Kong
  → Kong JWT plugin kiểm tra token
  → appid-header đọc sub, kiểm tra clientip, đặt X-AppinstanceID
  → MEPServer xử lý API
```

Signature không có sẵn trong bootstrap.json; phải tạo theo request. Host ký phải khớp URL đang dùng, ví dụ `127.0.0.1:28443`. Token gắn client IP nên lấy token và gọi API cần đi qua đường truy cập nhất quán.

Khi đăng ký service, MEPServer lưu dữ liệu registry và cấu hình route tương ứng trong Kong. Endpoint trả về có thể mang hostname nội bộ `mep-api-gw.mep`; từ host dùng địa chỉ gateway local, giữ path và gửi token phù hợp.

### HTTP-log

```text
Request qua Kong
  → plugin http-log gửi POST đến mep-mm5.mep
  → Nginx chuyển tới handler /mep/service_govern/v1/kong_log của MEPServer
  → MEPServer ghi index http-log trong Elasticsearch
```

Có index nhưng count bằng 0 ngay sau startup không đủ để kết luận pipeline lỗi. Cần tạo request, chờ ingest/refresh và xem log proxy/backend.

### DNS

```text
REST management hoặc thao tác cấu hình MEP
  → DNS server cập nhật record store
  → client gửi DNS UDP query
  → DNS server trả record đã cấu hình hoặc forward upstream
```

HTTP `/health` không thay thế kiểm tra phân giải qua UDP.

## 11. Sửa cấu hình, rebuild và quản lý dữ liệu

### Biết khi nào cần build, recreate hay chỉ restart

| Thay đổi | Thao tác phù hợp |
|---|---|
| Chỉ muốn dừng/running lại process | stop/start hoặc up |
| `.env`, environment, ports, secrets mount trong Compose | `up -d` để áp dụng cấu hình; restart đơn thuần không cập nhật cấu hình container |
| entrypoint.py, Dockerfile, patch hoặc source Go | Build image liên quan rồi `up -d` |
| mm5.conf bind mount | Kiểm tra cấu hình rồi restart/reload Nginx để nạp lại |
| chrony.conf | Rebuild mep-ntp vì file được COPY vào image, sau đó up |
| Dữ liệu ứng dụng | Dùng API/DB workflow phù hợp; không sửa trực tiếp Docker volume để tránh bỏ qua logic |

Ví dụ thay entrypoint cho MEPServer:

```bash
sh mep-local/compose.sh build mepserver
sh mep-local/compose.sh up -d --no-deps --wait mepserver
```

`entrypoint.py` là file dùng chung, nếu đổi logic ảnh hưởng nhiều module thì build/recreate các module liên quan. Build image thành công không tự cập nhật container đang chạy.

### Dừng và chạy lại

```bash
sh mep-local/compose.sh stop
sh mep-local/compose.sh up -d --wait --wait-timeout 240
```

`stop` giữ container/network/volume. Nếu muốn gỡ container/network project nhưng giữ dữ liệu:

```bash
sh mep-local/compose.sh down
```

Không dùng `down -v` cho thao tác dừng thông thường vì nó xóa named volume. Đổi tên project cũng sẽ tạo bộ volume mới theo prefix mới và khiến lab trông như mất dữ liệu dù volume cũ có thể vẫn còn.

Backup cần giữ secrets cùng dữ liệu PostgreSQL, MEPServer, MEPAuth và các volume cần phục hồi. Nên dùng backup DB nhất quán hoặc dừng dịch vụ trước khi sao chép dữ liệu thô; không coi một bản copy nóng tùy ý là backup đã kiểm chứng.

## 12. Các lỗi đã gặp và cách xử lý

| Triệu chứng | Nguyên nhân/kiểm tra | Cách đã xử lý hoặc giới hạn |
|---|---|---|
| docker-buildx: no such file | Symlink plugin trong Docker config người dùng hỏng | Dùng `.docker-cli/config.json` riêng trong mep-local |
| patch: not found | Go builder không có patch binary | Tách stage patched-source Alpine và cài patch tại đó |
| Token/service trả 502 sau backend recreate | Gateway có thể còn cache IP backend cũ | Giới hạn DNS TTL Kong; dùng hostname trong URL MEPAuth; proxy Nginx resolve runtime |
| Unable to read certificate; notification handler không đăng ký | Backend HTTP nhưng handler vẫn gọi TLSConfig lúc init | Mount gateway_cert và copy thành ssl/trust.cer trước khi exec MEPServer |
| edge/health 500 nhưng MEP đang chạy | LCM không có; controller ghi HTTP 500 trong probe LCM trước nhánh MEP | Ghi nhận đúng lỗi upstream; process probe riêng vẫn healthy; cần LCM thật cho workflow đầy đủ |
| healthcheck-m healthy nhưng tenant workflow lỗi | Chưa có Inventory/MECM token/host inventory | Cấu hình dependency thật, không lấy process health làm kết quả end-to-end |
| Elasticsearch query 404 | Query sai tên index | Dùng `/http-log/_count` |
| NTP unhealthy/không TRACEABLE | Upstream chưa sync hoặc UDP/123 bị chặn | Kiểm tra chronyc tracking/sources và kết nối; không giả local stratum |
| MEPAuth restart log 409 ở route/plugin | Code POST lại object Kong đã tồn tại | Đọc log và test API; trong lần triển khai này smoke vẫn pass, không reset DB để bỏ 409 |
| Container không ghi được `/usr/mep` | Quyền mount không cho UID 166 ghi | Kiểm tra volume/bind mount; giữ dữ liệu và khóa cũ khi sửa quyền |

Các lệnh chẩn đoán thường dùng:

```bash
sh mep-local/compose.sh logs --tail=100 mepserver mepauth
sh mep-local/compose.sh logs --tail=100 kong-service mep-mm5
sh mep-local/compose.sh logs --tail=100 postgres-db mep-elasticsearch
sh mep-local/compose.sh logs --tail=100 healthcheck healthcheck-m
```

Source có đoạn ghi nội dung request vào log, nên log có thể chứa thông tin xác thực.
Khi chia sẻ log để debug, chỉ lấy đoạn lỗi cần thiết và che credential/token.

Bộ triển khai hoàn tất khi các service khởi động, các luồng được công bố trong
[VALIDATION.md](VALIDATION.md) chạy thành công và source gốc vẫn nguyên vẹn.
Các workflow ngoài phạm vi repo hoặc chưa test được ghi riêng, không suy ra từ trạng thái healthy.
