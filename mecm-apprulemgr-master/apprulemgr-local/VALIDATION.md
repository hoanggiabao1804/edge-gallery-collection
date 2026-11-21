# Kiểm chứng AppRule Mgr local

## Đã kiểm tra trên source và artifact

- Đối chiếu `routers/router.go`: 7 method/path trong collection khớp route thực; AR06/AR07 là GET có thay đổi dữ liệu sync.
- `patches/apprulemgr.patch` được thử `patch --dry-run --batch --fuzz=0 --forward -p1` trên bản sao `util/util.go`, `models/appd_rule_config.go`, `controllers/rulemgr.go`; không sửa checkout.
- `python3 postman/build_collection.py` tạo collection JSON 7 request; JSON được parse và đối chiếu URL/ID.
- `python3 -m py_compile` cho `prepare.py`, `entrypoint.py`, `smoke.py`, `e2e.py`, `postman/build_collection.py`.
- `docker compose config --quiet` sau khi chạy `prepare.py` để xác minh cấu hình, đường dẫn cert và biến môi trường.

## Kiểm tra runtime sau build

```bash
cd ~/Documents/mec/edge_gallery/mecm-apprulemgr-master/apprulemgr-local
./compose.sh up -d --build
docker compose ps
python3 smoke.py
docker compose exec apprulemgr wget -qO- http://mep-mm5.mep/healthcheck
docker compose exec postgres psql -U apprulemgr -d apprulemgrdb -c '\dt'
docker compose logs --tail=80 apprulemgr postgres
```

Để xác nhận end-to-end, chạy `python3 e2e.py` hoặc import Postman và chạy AR02 -> AR03 -> AR06 -> AR04 -> AR03 -> AR06 -> AR05 -> AR07. Health hoặc TCP không chứng minh AppD đã cấu hình thành công trên MEP. Kết quả thực tế của phiên triển khai được ghi bên dưới.

## Kết quả của phiên triển khai

Ngày 2026-11-14: `docker compose up -d --build` thành công; `apprulemgr` và `postgres` healthy. `python3 smoke.py` trả `200 ok`. Từ container AppRule Mgr, `wget http://mep-mm5.mep/healthcheck` trả `ok`. PostgreSQL có 17 bảng do ORM tạo. `python3 e2e.py` thành công với tenant/app UUID tạm: AR02 POST 200 SUCCESS, AR06 trả record DNS TTL 30, AR03 GET TTL 30, AR04 PUT 200 SUCCESS, AR06 trả TTL 60, AR03 GET TTL 60, AR05 DELETE 200 SUCCESS, AR07 trả stale record và xóa marker. Script dùng tên miền `.test.` và IP `192.0.2.10`, rồi dọn AppD tạm.

Lần thử đầu với rule rỗng bị MEP từ chối `no modification data found in the input`; upstream vẫn ghi record local sai. Patch hiện chặn ghi DB khi MM5 trả HTTP khác 200. Sau rebuild, POST AppD rỗng trả 404 như MM5 và truy vấn DB theo tenant/app UUID test cho count `0`. Record sai từ lần thử đầu đã được xóa theo đúng ID; hiện `appd_rule_rec` và `stale_appd_rule` đều có count `0`. Fixture Postman đã sửa thành một DNS rule. Endpoint auth bằng JWT MECM chưa được test vì stack này chưa có User Management/JWT public key và validator upstream có lỗi. Traffic rule thật, `state`, và tác động dataplane ngoài DNS fixture cũng chưa được xác minh.
