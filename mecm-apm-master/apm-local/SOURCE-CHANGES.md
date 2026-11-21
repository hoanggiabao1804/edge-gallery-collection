# Source changes

Không sửa `pom.xml`, `src/`, `docker/` hoặc `configs/` của `mecm-apm-master`. Không cần patch. Toàn bộ file thêm nằm trong `apm-local/`: Dockerfile build độc lập, Compose, `.env.example`, bản sao `dependencies/eg-parent-pom.xml`, script vận hành/smoke, checklist, Postman và tài liệu. Parent POM được dùng ở build stage; không thay đổi logic APM.
