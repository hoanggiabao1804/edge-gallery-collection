# MECM AppRule Mgr local

Thư mục này chạy `mecm-apprulemgr-master` cùng PostgreSQL trong Docker và nối AppRule Mgr với MEP local đang chạy. Source gốc không bị sửa: Docker build copy source rồi áp dụng [patch](patches/apprulemgr.patch) trong image.

Sơ đồ triển khai và luồng liên repo: [AppRuleMgr](../../diagrams/04-apprulemgr-local.md), [tổng thể](../../diagrams/01-overall-architecture.md), [đăng ký service và subscription](../../diagrams/09-service-registration-and-consumption.md).

## Yêu cầu

- `mep-master/mep-local` ở cùng cấp đã chạy; Docker network `mep-local_mep` và `mep-mm5.mep` phải tồn tại.
- Docker Engine + Compose v2; Python 3 để tạo `.env`; mạng để tải image và Go dependencies lần build đầu.
- Cổng `38096` trên host chưa được dùng. Có thể đổi qua `APPRULEMGR_PORT` trong `.env`.

## Chạy

```bash
cd ~/Documents/mec/edge_gallery/mecm-apprulemgr-master/apprulemgr-local
python3 prepare.py
docker compose config --quiet
docker compose up -d --build
docker compose ps
curl -i http://127.0.0.1:38096/apprulemgr/v1/health
```

Hoặc dùng `./compose.sh up -d --build`; wrapper tự chạy `prepare.py`. `.env` chứa mật khẩu DB ngẫu nhiên, quyền `0600`. Không đưa `.env` vào Git hoặc Postman.

## Xác minh MEP và DB

```bash
docker compose exec apprulemgr wget -qO- http://mep-mm5.mep/healthcheck
docker compose exec postgres psql -U apprulemgr -d apprulemgrdb -c '\dt'
docker compose logs --tail=80 apprulemgr postgres
python3 smoke.py
# Tùy chọn: tạo/sửa/xóa AppD thử nghiệm trên MEP, rồi dọn marker sync
python3 e2e.py
```

Health của AppRule Mgr chứng minh process HTTP chạy; `wget` từ container chứng minh tên DNS/network tới MEP. Để chứng minh luồng AppD, chạy `python3 e2e.py` (tạo DNS AppD tạm rồi xóa) hoặc AR02–AR05 theo [API checklist](API-TEST-CHECKLIST.md) bằng [Postman collection](postman/apprulemgr-local.postman_collection.json). AR06–AR07 là GET có side effect trong DB, nên không chạy cùng smoke mặc định.

Đọc [DEPLOYMENT-WALKTHROUGH.md](DEPLOYMENT-WALKTHROUGH.md) để hiểu từng stage Dockerfile/Compose, [SOURCE-CHANGES.md](SOURCE-CHANGES.md) để xem patch, [VALIDATION.md](VALIDATION.md) để xem kết quả kiểm tra, và [postman/README.md](postman/README.md) để dùng biến/script.

## Dừng/chạy lại

```bash
docker compose down
docker compose up -d --build
```

`down` giữ volume PostgreSQL; `docker compose down -v` sẽ xóa dữ liệu AppRule Mgr. Không đổi mật khẩu `.env` khi volume DB cũ còn tồn tại nếu chưa đổi mật khẩu trong PostgreSQL.
