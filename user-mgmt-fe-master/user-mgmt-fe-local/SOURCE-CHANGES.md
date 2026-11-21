# Thay đổi source upstream

**Không có sửa đổi** trong `src/`, `public/`, `package.json`, `vue.config.js` hoặc source User Management BE. Không có patch build cần áp dụng.

Mọi file triển khai nằm trong `user-mgmt-fe-local/`: Dockerfile, Nginx proxy, Compose, smoke/Postman và tài liệu. Docker build chỉ đọc/copy source vào image; `vue-cli-service build` không dùng script upstream `npm run build` vì script đó chạy `lint --fix`.

Nếu về sau phải sửa source để tương thích local, tạo patch trong `user-mgmt-fe-local/patches/`, áp dụng **chỉ trong Docker build** và cập nhật file này bằng tên file, dòng/thành phần thay đổi, lý do và lệnh kiểm chứng. Không sửa trực tiếp checkout upstream.
