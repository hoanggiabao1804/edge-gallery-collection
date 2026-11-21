# Validation — MEPM FE local

Kiểm tra trên stack đang chạy ngày 2026-11-14:

| Kiểm tra | Kết quả |
|---|---|
| `docker compose config --quiet` | Pass |
| `./compose.sh up -d --build` | Pass; Vue CLI build hoàn tất, chỉ có 2 cảnh báo kích thước bundle/asset |
| `docker compose ps` | `mepm-fe` Up (healthy), bind `127.0.0.1:38200->8200` |
| `python3 smoke.py` | 8/8 request pass: SPA, FE health, AppLCM, rescontroller, AppRule Mgr, MEP services, MEP subscription statistic, login AppLCM |
| Chrome headless `/#/login` | Exit 0; DOM Vue có trường `uname` và `upass` |
| GET AppD `mec-hello-app` qua FE proxy | 200, body AppD thật từ AppRule Mgr |
| GET host/package qua FE proxy | 404 `records does not exist` từ AppLCM vì DB hiện chưa có bản ghi; proxy hoạt động |
| GET MEP `kong_log` qua FE proxy | HTTP 200 nhưng body `runtime error: invalid memory address or nil pointer dereference` từ MEP local; FE đã được patch để bỏ qua biểu đồ call count khi response không có `data` hợp lệ |
| Postman JSON, Python scripts | JSON parse và `py_compile` pass |

Đã kiểm tra `lcmcontroller`, `rescontroller`, `apprulemgr` bằng URL đi qua Nginx trên cổng 38200, không chỉ gọi trực tiếp backend. Lượt Chrome headless ở route MEP Info bị frontend chuyển về login do chưa có session, nên chưa xác nhận bằng browser sau khi đăng nhập; script smoke xác nhận các API mà trang đó sử dụng trừ `kong_log` lỗi từ backend.

## Lệnh tái kiểm tra

```bash
cd ~/Documents/mec/edge_gallery/mecm-mepm-fe-master/mepm-fe-local
./compose.sh ps
python3 smoke.py
curl -i http://127.0.0.1:38200/lcmcontroller/v1/mep/services
curl -i http://127.0.0.1:38200/lcmcontroller/v1/mep/subscribe_statistic
```

Để mở các màn host/package/instance có dữ liệu, tạo MEC host/package hợp lệ theo checklist AppLCM; để có số liệu call count, xử lý endpoint `kong_log` ở MEP local. Việc UI khởi động thành công không thay thế hạ tầng MEC host/VIM/Prometheus cho các thao tác quản lý tài nguyên.
