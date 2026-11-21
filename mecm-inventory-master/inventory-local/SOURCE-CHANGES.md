# Source changes

Không sửa file trong `inventory/` hoặc `mecm-north/`; không có patch nguồn. Toàn bộ thay đổi nằm trong `inventory-local/`:

- `Dockerfile`, `Dockerfile.dockerignore`, `dependencies/eg-parent-pom.xml`: build hai module và parent Maven ngoài source.
- `compose.yaml`, `.env.example`, `init-dbs.sh`, `mepm-proxy.conf`: runtime, DB và kết nối liên repo.
- `compose.sh`, `get-mepm-ip.sh`, `smoke.py`: vận hành và kiểm thử.
- `postman/`, checklist và tài liệu: hướng dẫn API.

Khi nguồn thay đổi, build image mới với `./compose.sh up -d --build`; không có bước `git apply`.

2026-11-20: bổ sung route `/rescontroller/` vào `mepm-proxy.conf` để AppO chuyển tiếp nhóm Resource Manager đến AppLCM ResController; vẫn không sửa source.

2026-11-20: proxy Nginx dùng `resolver 127.0.0.11` và `proxy_pass` biến hostname để tra lại IP container sau khi upstream restart; khắc phục 502 do IP cũ.
