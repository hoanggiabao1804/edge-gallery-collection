# Kết quả triển khai — 09/10/2026 (Asia/Ho_Chi_Minh)

Đã triển khai tại `/home/msi/Documents/mec/edge_gallery/mep-master/mep-local`,
project Docker Compose `mep-local`. Các container được để chạy để tiếp tục test API.

## Đã kiểm tra thực tế

| Hạng mục | Kết quả |
|---|---|
| Source clean | SHA-256 của 197 file gốc không đổi; chỉ thêm file dưới mep-local |
| Compose | config --quiet thành công |
| Build source | MEPServer, MEPAuth, DNS, healthcheck, healthcheck-m build bằng Go 1.14.2 |
| Gateway plugin | Image Kong nạp appid-header từ source clean |
| Runtime | 10 service healthy; kong-migrations exited 0 |
| TLS gateway | HTTPS 28443; Python xác minh certificate với gateway.crt, không skip verification |
| Authentication | Mp1 thiếu JWT trả 401; AK/SK ký mới lấy JWT và gọi transports thành công |
| Service discovery | Gọi qua gateway, MEP kết nối MEPAuth bằng hostname Docker thành công |
| Service lifecycle | POST 201 → GET → gọi route Kong được tạo → DELETE 204 |
| DNS | Thêm record qua REST → nhận A record thực qua UDP 28053 → xóa record test |
| NTP | Chrony Leap status Normal; MEP timing API trả TRACEABLE |
| Elasticsearch | Index `http-log` có 17 document tại lần kiểm tra sau hai vòng smoke; count có thể tăng sau các request tiếp theo |
| Mm5 proxy | Log ghi POST /mep/service_govern/v1/kong_log trả 200, chuyển tiếp sang MEP thật |
| Restart/recreate | Recreate MEPServer/MEPAuth, smoke chạy lại thành công với credential/volume giữ nguyên |
| Notification handler | InstanceEtsiEventHandler đăng ký thành công sau khi mount trust certificate |
| Callback | Gọi trực tiếp MEP callback, nhận 204; HTTP receiver tạm trong container DNS nhận đúng payload và được dọn sau test |

Smoke được chạy lại sau thay đổi cuối cùng về trust certificate và tất cả ca trong
smoke.py đều pass. Bài callback trực tiếp không chứng minh callback qua gateway
hay toàn bộ subscription/termination workflow đã được kiểm thử.

## Giới hạn và hành vi source quan sát được

- Không triển khai LCM, Inventory hoặc MEP-Agent vì source của chúng không nằm trong repo.
  Healthcheck-m process healthy, nhưng workflow tenant/Inventory chưa test end-to-end.
- `/health-check/v1/edge/health` trả **500 khi LCM chưa có**, dù log xác nhận MEP probe
  thành công. `LcmHealthQuery()` gọi HandleLoggingForError → WriteHeader(500) trước
  khi `Get()` kiểm tra nhánh OR tới MEP. Giữ nguyên hành vi upstream, không giả LCM.
  Readiness của container edge dùng endpoint process `/edge/action/start`.
- HTTPS ở gateway, HTTP trong mạng Docker. Không tuyên bố đây là TLS toàn tuyến như
  deployment gốc trong docs. Các cổng host chỉ nghe 127.0.0.1.
- Dataplane none không áp dụng luật lên UPF thật. Chưa kiểm thử toàn bộ API AppD,
  traffic rule, notification subscription, graceful termination hay tất cả ca lỗi.
- MEPAuth khởi động lại có thể log 409 khi POST lại route/plugin Kong đã tồn tại;
  smoke sau restart vẫn pass. Không xóa/reset database để che lỗi này.

## Chạy lại

```bash
cd /home/msi/Documents/mec/edge_gallery/mep-master
sh mep-local/compose.sh ps -a
python3 mep-local/smoke.py
python3 mep-local/verify-source.py
sh mep-local/compose.sh exec -T mep-elasticsearch \
  curl -fsS http://localhost:9200/http-log/_count
```

Chi tiết diff và cấu hình runtime: [SOURCE-CHANGES.md](SOURCE-CHANGES.md).
Hướng dẫn khởi động/dừng, cổng và đối chiếu docs: [README.md](README.md).
