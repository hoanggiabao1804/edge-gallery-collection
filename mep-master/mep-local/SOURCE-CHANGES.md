# Source và các điều chỉnh local

## File upstream trên host

Không sửa trực tiếp bất kỳ file nào ngoài `mep-local/`. File baseline SHA-256 của
197 file gốc nằm trong `source-baseline.sha256.json`, tạo trước triển khai ngày 09/10/2026.
Kiểm tra:

```bash
python3 mep-local/verify-source.py
```

## Patch chỉ áp dụng khi build image

`Dockerfile.go` copy module vào stage `patched-source`, chạy patch với `--fuzz=0`,
rồi copy kết quả sang Go builder. Source ở thư mục host không bị ghi lại.
Các patch là unified diff có đầy đủ dòng trước/sau và số dòng:

| Patch | File gốc / vị trí | Nội dung và lý do |
|---|---|---|
| [mepserver.patch](patches/mepserver.patch) | `mepserver/common/util/meputil.go`, khoảng dòng 803, phần đọc địa chỉ MEPAuth | Đọc thêm `MEPAUTH_HOST`, kiểm tra hostname và giữ hostname trong URL để HTTP client resolve lúc kết nối; Mm5 có thể cache URL từ trước khi MEPAuth chạy. Code gốc đòi IP literal từ biến Service Kubernetes; Docker dùng service name và đổi IP khi recreate. Không đặt biến mới thì giữ hành vi cũ. |
| [healthcheck.patch](patches/healthcheck.patch) | `healthcheck/controllers/edgeHealth.go`, imports và hai hàm LcmHealthQuery/MepHealthQuery | Cho phép `LCM_HEALTH_URL`, `MEP_HEALTH_URL` ghi đè địa chỉ HTTPS/NodePort hardcode. Không đặt thì dùng default gốc. |
| [healthcheck-m.patch](patches/healthcheck-m.patch) | `healthcheck-m/controllers/run.go`, imports và getMecHostList, khoảng dòng 200 | Cho phép `INVENTORY_URL` trỏ Inventory thật ngoài Docker; fallback giữ URL gốc. |

Không patch MEPAuth, DNS hoặc Kong plugin. Kong plugin được copy từ source clean.
Nếu bỏ các patch, phải cung cấp mô hình địa chỉ/NodePort tương đương Kubernetes;
không chỉ xóa patch rồi giữ nguyên Compose hiện tại.

## Cấu hình runtime khác mặc định upstream

`entrypoint.py` copy template `conf` vào volume `/usr/mep` rồi sửa **bản runtime**:

- MEPServer nghe HTTP 8088, dùng Kong Admin HTTP 8001, DNS nội bộ 8080,
  `dnsAgent.type=all`, `dataplane.type=none`; copy certificate local vào `ssl/trust.cer` để khởi tạo notification handler.
- MEPAuth nghe HTTP 8090, kết nối PostgreSQL/Kong/MEPServer bằng service name;
  tạo mepauth.properties từ secret, copy RSA JWT keys. Properties là bản ghi tạm
  để ứng dụng tiêu thụ; secret gốc không bị app xóa.
- Healthcheck edge dùng port nội bộ 32759 vì controller peer gọi cứng port đó;
  center giữ 9529. Local IP được suy ra từ container nếu chưa đặt EDGE_IP.
- HTTPS kết thúc ở Kong 8443, publish localhost 28443, certificate riêng do prepare.py tạo.
  Backend giữa container vẫn HTTP; đây không phải cấu hình TLS toàn tuyến trong docs.

Thay Dockerfile gốc bằng Dockerfile riêng trong mep-local: giữ Go 1.14.2,
CGO_ENABLED=0, runtime Alpine 3.20, UID 166, build cache và stage patch tách biệt.
Dockerfile-specific `.dockerignore` chỉ đưa source cần thiết và script build vào context;
không đưa `.env`, secrets hoặc dữ liệu volume vào image.

## Tách biệt và quay lui

Project Compose `mep-local`, image/tag riêng, volume và network do Compose prefix.
Không tái sử dụng credential hoặc volume của lab cũ.
`sh mep-local/compose.sh down` chỉ dừng/xóa container và network project này, giữ volume.
Muốn quay về source gốc để build theo cách khác: không sử dụng Dockerfile mep-local;
source trên host vốn đã nguyên bản. Giữ secrets cùng backup volume nếu cần chạy lại lab.
