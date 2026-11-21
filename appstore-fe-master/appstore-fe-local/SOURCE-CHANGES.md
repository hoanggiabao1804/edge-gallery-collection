# Source changes

Checkout upstream **không bị sửa**. [Dockerfile](Dockerfile) áp [patches/local-integration.patch](patches/local-integration.patch) vào bản copy trong image, trước lúc build Vue. [create_patch.py](create_patch.py) có thể sinh lại diff từ source sạch để review.

| File upstream trong patch | Điều chỉnh và lý do |
|---|---|
| `src/main.js` | Đưa JWT của tab vào axios header `access_token` để AppStore BE xác thực. |
| `src/tools/api.js` | Thay `/auth/login-info` gateway bằng claim JWT User Management, kiểm hạn token; logout xóa sessionStorage. Gateway gốc không chạy local và endpoint User Management cùng tên có schema khác. |
| `src/components/layout/Nav.vue` | Bỏ mở WebSocket nếu không có gateway session ID. |
| `public/index.html` | Bỏ đoạn tải Intelliticks CDN bên ngoài để bản local không phụ thuộc analytics bên thứ ba. |

Các file khác trong `appstore-fe-local/` là overlay Compose, Nginx, login lab, smoke, Postman và tài liệu. Không có sửa trực tiếp vào `src/`, `public/` hoặc lock file của checkout.
