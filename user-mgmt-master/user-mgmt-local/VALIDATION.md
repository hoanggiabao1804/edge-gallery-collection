# Validation

Chạy tại `user-mgmt-local/`:

```bash
python3 -m py_compile prepare.py smoke.py
docker compose config --quiet
./compose.sh up -d --build
docker compose ps
curl -sS -H 'X-Domain-Name: default' -H 'X-Project-Name: default' http://127.0.0.1:38100/v4/default/registry/microservices
python3 smoke.py --skip-mecm
./connect-mecm.sh
python3 smoke.py
```

Kết quả đã quan sát trên host ngày 2026-11-14: build User Management BE, AppLCM lcmcontroller/k8splugin, AppRuleMgr đều thành công; bốn container của stack User Management healthy/đang chạy; Service Center trả `user-mgmt-be` trong danh sách đăng ký; U01/U02 pass; U03 404 `retCode=31303` do chưa có host; U04 401; U05 404 do AppD ID probe không tồn tại; U06 401. `JWT_PUBLIC_KEY` của cả ba container Go khớp public PEM; k8splugin còn tham gia network `minikube`. Đây là bằng chứng token thật được hai service MECM xác minh và token sai bị chặn. Không khẳng định toàn bộ API đã chạy end-to-end với resource/record thật.

Nếu U02 403, kiểm cookie `XSRF-TOKEN` và header `X-XSRF-TOKEN`; nếu U03 401, kiểm `JWT_PUBLIC_KEY` trong Compose override và patch image; nếu U03 500, xem log `lcmcontroller` trước khi kết luận lỗi auth. `docker compose logs --tail=100 user-mgmt-be` giúp xác định lỗi Service Center/DB/Redis khi startup.

Đối chiếu source nguyên bản:

```bash
patch --dry-run --fuzz=0 -d ../../mecm-applcm-master/lcmcontroller -p1 < ../../mecm-applcm-master/applcm-local/patches/lcmcontroller-auth.patch
patch --dry-run --fuzz=0 -d ../../mecm-applcm-master/k8splugin -p1 < ../../mecm-applcm-master/applcm-local/patches/k8splugin-auth.patch
patch --dry-run --fuzz=0 -d ../../mecm-apprulemgr-master -p1 < ../../mecm-apprulemgr-master/apprulemgr-local/patches/apprulemgr-auth.patch
```

Các lệnh `--dry-run` không sửa checkout. Không dùng `docker compose down -v` trong lúc xác minh nếu cần giữ dữ liệu DB.
