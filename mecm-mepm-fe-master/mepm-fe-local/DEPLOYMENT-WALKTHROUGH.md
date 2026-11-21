# Từng bước triển khai MEPM FE local

## 1. Đọc mã và xác định quan hệ

`src/tools/request.js` định nghĩa toàn bộ base URL API. Nó gọi `/lcmcontroller/v1`, `/lcmcontroller/v2`, `/rescontroller/v1`, `/apprulemgr/v1`. Các màn MEP Info gọi LCM `.../mep/services`, `.../mep/subscribe_statistic`, `.../mep/kong_log`; browser không gọi trực tiếp MEP. `src/user/Login.vue` gọi `POST /lcmcontroller/v1/login` qua `name`/`key`, rồi lưu `authenticate_id` vào `sessionStorage.userId`. LCM dùng ID đó trên `/tenants/:tenantId/...`.

## 2. Build source cũ mà không sửa source checkout

`Dockerfile` dùng hai stage. `node:14-bullseye` chứa toolchain của Vue CLI 4/Webpack 4; Node mới dùng OpenSSL 3 có thể làm Webpack 4 lỗi. Stage build `COPY . .`, áp dụng `patches/local-build.patch`, chạy `npm install`, rồi gọi trực tiếp `vue-cli-service build`. Không chạy `npm run build` vì script gốc có `lint --fix` và có thể sửa mã trong build context. `Dockerfile.dockerignore` bỏ `node_modules`, `dist`, Git và `.env` khỏi context; tài nguyên trong `public/` vẫn được giữ đầy đủ.

Patch build đổi `node-sass` (native module của Node cũ) sang Dart Sass và ghim Vue cùng version với `vue-template-compiler` 2.6.14 để tránh mismatch. Do repo không có lockfile, npm resolve lại transitive dependencies khi build sạch; kết quả build có thể thay đổi theo registry. Sau khi build thành công, có thể bổ sung lockfile trong thư mục local ở vòng cải tiến sau.

Stage runtime dùng `nginx:1.27-alpine` và chỉ copy `dist`, không mang Node/npm vào container chạy. `HEALTHCHECK` GET `/healthz` trên cổng nội bộ 8200. `EXPOSE 8200` mô tả cổng container; host bind ở Compose.

## 3. Chuyển API sang cùng origin

Source gốc tính API bằng `window.location.href` rồi ép cổng 30000/30102/31252; browser trên `38200` sẽ gọi sai cổng. Patch đổi base thành `window.location.origin`, giữ nguyên đường dẫn `/lcmcontroller/...`, `/rescontroller/...`, `/apprulemgr/...`. Ba hàm MEP Info trước đó lấy `nodeIp` để gọi trực tiếp IP node với cổng cố định; patch cho chúng gọi LCM qua proxy cùng origin. Trong stack local LCM trỏ cố định tới MEP local `mep-mm5.mep`, nên cách này phù hợp một MEP duy nhất. `nodeIp` vẫn được truyền bởi các view, nhưng không chọn MEP khác; muốn test đa host phải triển khai gateway/LCM tương ứng cho mỗi host.

MEP local hiện trả HTTP 200 với body lỗi không phải JSON cho `kong_log` khi chưa có dữ liệu log. Patch trong `MepInfo.vue` kiểm tra cấu trúc response trước khi vẽ số lần gọi, để màn hình vẫn hiển thị danh sách service/subscription. Số lần gọi sẽ trống cho tới khi backend trả JSON hợp lệ; patch không giả lập số liệu.

## 4. Nginx và Docker networks

`nginx.conf` phục vụ SPA bằng `try_files ... /index.html`, để Vue Router mở trang sâu/refesh vẫn tải UI. Ba `location` proxy giữ nguyên path gốc vì `proxy_pass` không có URI suffix. Ví dụ `GET /lcmcontroller/v1/health` đi tới `http://lcmcontroller:8094/lcmcontroller/v1/health`. Nginx nhận body package tối đa 200 MB và timeout đọc upstream 120 giây; package lớn hơn cần tăng giới hạn tương ứng. `/healthz` trả 200 chỉ đo FE process, còn `smoke.py` kiểm tra backend end-to-end.

`compose.yaml` gắn FE vào hai external networks `applcm-local_applcm` và `apprulemgr-local_apprulemgr`; Docker DNS nhận được `lcmcontroller`, `rescontroller`, `apprulemgr` trên đúng mạng. FE không cần vào mạng `mep-local_mep`: AppLCM và AppRule Mgr đã ở mạng đó. FE bind `127.0.0.1:38200` nên chỉ host local truy cập. `no-new-privileges` hạn chế nâng quyền process; không dùng `cap_drop: ALL` vì image Nginx mặc định cần `CHOWN` cho thư mục cache khi khởi động. `restart: unless-stopped` tự khởi động lại nếu Docker restart.

Compose không thể `depends_on` một service của stack ngoài. `compose.sh up` chạy `preflight.py`: kiểm tra 2 networks và health 3 backend trên host trước khi tạo FE. Nếu bạn đổi cổng các backend, cập nhật URL trong `preflight.py` hoặc chạy `docker compose up` trực tiếp sau khi tự xác minh backend.

## 5. Trình tự chạy và kiểm thử

1. Khởi động MEP local, AppLCM local, AppRule Mgr local như README riêng của từng repo. Đợi chúng healthy.
2. Trong `mepm-fe-local`, chạy `./compose.sh up -d --build`. Wrapper tạo `.env` từ mẫu nếu chưa có, kiểm tra dependency, rồi gọi Docker Compose.
3. Chạy `python3 smoke.py`. Script lấy index.html, `/healthz`, 3 backend health qua proxy và thử login AppLCM seed; script không ghi dữ liệu.
4. Mở `http://127.0.0.1:38200/`, login `admin`/key rỗng (nếu seed chưa đổi). Kiểm tra Overview, Host list, Package list. Với màn AppD, phải có app instance ID hợp lệ từ AppLCM/MEP.
5. Import `postman/mepm-fe-local.postman_collection.json` và environment tương ứng. Chạy FE01–FE12 theo [API-TEST-CHECKLIST.md](API-TEST-CHECKLIST.md); FE12 phản ánh lỗi dữ liệu Kong log hiện có ở MEP local.

Nếu Nginx trả `502`: kiểm tra `docker compose logs mepm-fe`, `docker network inspect` hai mạng, và container backend. Nếu browser gọi cổng `30000`: image cũ vẫn đang chạy, rebuild bằng `./compose.sh up -d --build`. Nếu login thành công mà danh sách trống: backend DB chưa có host/package/instance; proxy không tạo dữ liệu.
