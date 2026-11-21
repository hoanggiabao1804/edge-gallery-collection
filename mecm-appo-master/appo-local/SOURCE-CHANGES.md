# Source changes

Không sửa source `mecm-appo-master`: `pom.xml`, `src/`, `docker/`, `configs/` giữ nguyên; **không có patch source**. Các file mới đều trong `appo-local/`: Dockerfile, Compose, parent POM build dependency, `.env.example`, script vận hành/smoke, checklist, Postman và tài liệu.

Thay đổi liên repo để AppO có đường gọi ResController: thêm route `/rescontroller/` trong `mecm-inventory-master/inventory-local/mepm-proxy.conf`. Đây là cấu hình local, không phải sửa source Inventory; thay đổi này đã được ghi trong `mecm-inventory-master/inventory-local/SOURCE-CHANGES.md`.
