# MECM MEPM FE local

MEPM FE là giao diện Vue 2. Bản local chạy một container Nginx để phục vụ UI và proxy cùng origin tới ba API đã triển khai: AppLCM (`lcmcontroller`, `rescontroller`) và AppRule Mgr (`apprulemgr`). Hai backend này đã nối MEP; FE không có API MEP trực tiếp trong `src/tools/request.js`.

Sơ đồ triển khai và luồng liên repo: [MEPM FE](../../diagrams/06-mepm-fe-local.md), [tổng thể](../../diagrams/01-overall-architecture.md).

## Chạy nhanh

Yêu cầu: Docker Compose v2; `mep-master/mep-local`, `mecm-applcm-master/applcm-local`, `mecm-apprulemgr-master/apprulemgr-local` cùng cấp và đang chạy. Cần mạng tải npm packages/image cho lần build đầu. Mặc định cổng `38200` chưa bị chiếm.

```bash
cd ~/Documents/mec/edge_gallery/mecm-mepm-fe-master/mepm-fe-local
./compose.sh up -d --build
./compose.sh ps
python3 smoke.py
```

Mở `http://127.0.0.1:38200/`. Ở trang đăng nhập dùng user `admin`, để trống password theo bản AppLCM local hiện tại; captcha do UI tự tạo. Sau login, `authenticate_id` do AppLCM trả về được lưu làm `userId`/tenant ID trong sessionStorage. Nếu đã đổi key của admin ở AppLCM thì dùng key mới. Tài khoản seed trong AppLCM local hiện có key rỗng, chỉ phù hợp demo trên localhost.

Khi chạy từ host khác, sửa bind `127.0.0.1` trong `compose.yaml` theo môi trường của bạn. Muốn đổi cổng host, sửa `MEPM_FE_PORT` trong `.env` (wrapper tạo từ `.env.example`), rồi chạy lại `./compose.sh up -d`; đặt cùng giá trị cho lệnh smoke: `MEPM_FE_PORT=... python3 smoke.py`.

## Kiểm tra

`python3 smoke.py` chỉ đọc và kiểm tra UI, 3 proxy backend, service/subscription MEP qua AppLCM, login AppLCM. Postman collection ở `postman/` có thêm các request danh sách và AppD. Kết quả build/chạy thực tế nằm trong [VALIDATION.md](VALIDATION.md). Từng quyết định Dockerfile, Compose, proxy, patch được giải thích tại [DEPLOYMENT-WALKTHROUGH.md](DEPLOYMENT-WALKTHROUGH.md); các thay đổi source chỉ trong image được liệt kê tại [SOURCE-CHANGES.md](SOURCE-CHANGES.md).

Dừng container: `./compose.sh down`. Backend và dữ liệu của chúng không bị ảnh hưởng. FE không có volume database.

## Phạm vi tích hợp

- Trang overview, host, package/instance dùng AppLCM; AppD dùng AppRule Mgr; resource pages dùng rescontroller.
- AppLCM và AppRule Mgr đã nối MEP local ở phía server. Không cần browser truy cập MEP gateway.
- Các thao tác deploy VM/container, import image, KPI host vẫn phụ thuộc MEC host/VIM/OpenStack/Kubernetes/Prometheus thật và dữ liệu package hợp lệ. UI chạy không tự tạo hạ tầng đó. Trong dữ liệu hiện tại, FE07/FE08 trả 404 `records does not exist` vì chưa có host/package; FE09 đọc AppD đã có thành công.
- Luồng login của FE dùng header `name`/`key` của AppLCM, không dùng Bearer `mecmToken` trong các Postman checklist cũ. Không nhầm hai cơ chế.
