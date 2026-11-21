# Source changes

Không chỉnh trực tiếp các file gốc `package.json`, `src/tools/request.js` hoặc `src/mep/MepInfo.vue`. `Dockerfile` copy source vào image rồi áp dụng [`patches/local-build.patch`](patches/local-build.patch) bằng `patch -p1` trước `npm install`/build. Nếu source upstream đổi làm patch không khớp, build sẽ dừng; cập nhật patch và ghi lại ở đây.

| File trong image | Chỗ đổi | Lý do |
|---|---|---|
| `package.json` | `node-sass` -> `sass`; `vue` và `vue-template-compiler` ghim `2.6.14` | Build Vue 2 cũ ổn định với Node 14, tránh native Sass và compiler lệch version. |
| `src/tools/request.js` | Base URLs dùng `window.location.origin` | Nginx local nhận UI và proxy API trên cùng host/cổng. |
| `src/tools/request.js` | Ba phương thức lấy MEP info gọi `lcmcontrollerApi` thay vì `nodeIp:serverPort` | Browser không truy cập thẳng node IP và cổng deployment cũ. |
| `src/mep/MepInfo.vue` | Kiểm tra body `kong_log` trước khi đọc `data.appServices`; dùng mảng rỗng nếu thiếu trường | MEP local hiện trả body lỗi không phải JSON khi chưa có Kong log; trang MEP Info vẫn hiển thị các thống kê khác. |

Các file mới đều nằm trong `mepm-fe-local/`. `nginx.conf` ở root repo là cấu hình upstream cũ và không được sửa hoặc dùng trong bản local.
