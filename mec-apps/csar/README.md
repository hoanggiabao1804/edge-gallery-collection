# Đóng gói MEC hello app thành CSAR cho AppLCM

Gói này phục vụ chuỗi L19 (upload) → L31/L32 (phân phối) → L20/L22 (tạo và kiểm tra instance). Chạy lệnh từ thư mục gốc `edge_gallery`. Đây là gói theo cấu trúc mà source EdgeGallery AppLCM/K8s plugin hiện tại đọc được; chưa phải gói CSAR đã ký hoặc chứng nhận tương thích mọi MEC platform.

## 1. Chuẩn bị image chạy trên Minikube

```bash
docker build -t mec-hello-app:local mec-apps
minikube -p minikube image load mec-hello-app:local
minikube -p minikube image ls | grep mec-hello-app
```

Chart tham chiếu image `mec-hello-app:local` với `imagePullPolicy: Never`. CSAR chỉ chứa **mô tả** image, không nhúng tar image. K8s plugin hiện đọc `SwImageDesc.json` nhưng phần tự load image trong source chưa được cài đặt. Vì vậy phải load image vào Minikube trước L20. Nếu dùng cluster khác, thay tag và cách phân phối image cho phù hợp rồi build lại CSAR.

## 2. Build và kiểm tra gói

```bash
python3 mec-apps/csar/build.py
unzip -t mec-apps/dist/mec-hello-app.csar
unzip -l mec-apps/dist/mec-hello-app.csar
helm lint mec-apps/csar/chart/mec-hello-app
helm template mec-hello-app mec-apps/csar/chart/mec-hello-app --namespace default
```

File upload là `mec-apps/dist/mec-hello-app.csar`, dung lượng khoảng 3 KB. Script chỉ cần Python 3 standard library và tạo lại cùng nội dung theo thứ tự cố định. Có thể dùng `--output /đường/dẫn/khác.csar`. Nếu thay `app.py`, phải build lại Docker image; nếu thay chart hoặc AppD, chạy lại `build.py`. File trong `dist/` là artifact được sinh, không phải source.

Cấu trúc gói:

```text
mec-hello-app.csar (ZIP)
├── mec-hello-app.mf
├── TOSCA-Metadata/TOSCA.meta
├── APPD/APPD.zip
│   ├── TOSCA_VNFD.meta
│   └── Definition/MainServiceTemplate.yaml
├── Image/SwImageDesc.json
└── Artifacts/Deployment/Charts/mec-hello-app.tgz
    ├── mec-hello-app/Chart.yaml
    ├── mec-hello-app/values.yaml
    └── mec-hello-app/templates/{deployment,service}.yaml
```

- `.mf`: L19 đọc tên, nhà cung cấp, phiên bản và mô tả package từ đây. Metadata này không phải manifest Kubernetes.
- `APPD/APPD.zip`: L20 giải nén ZIP này, đọc `TOSCA_VNFD.meta` để tìm `Definition/MainServiceTemplate.yaml`, rồi dùng `app_configuration` để tạo cấu hình app auth trên MEP. AppD demo không khai báo service tự động; service đã đăng ký thủ công trên MEP là luồng khác.
- `Image/SwImageDesc.json`: L31/K8s plugin đọc danh sách image. Việc tự tải image lên cluster chưa được source triển khai.
- `Charts/*.tgz`: L20/K8s plugin giải nén chart, chèn `appInsId` và AK/SK vào `values.yaml`, rồi cài Helm. Vì thế `appconfig.appnamespace` và `appconfig.aksk` phải có mặt. Chart tạo Deployment và Service kiểu `NodePort`: cổng Service 8080, cổng node cố định 30081; Pod vẫn nghe 8080 và được kiểm tra bằng `/health`. Chart gắn nhãn `app` cho Pod và `svc` cho Service vì L22 tra cứu đúng các nhãn này; thiếu nhãn khiến L22 trả `pods: null` dù workload thực chạy. Namespace `default` tránh nhánh tạo namespace mới trong plugin.
- `TOSCA-Metadata/TOSCA.meta`: metadata CSAR theo fixture repo; source L19 không phân tích file này.

Không triển khai thủ công chart bằng `helm install` trước L20: plugin dùng tên release cố định `mec-hello-app`; release trùng tên có thể khiến L20 thất bại. Pod smoke độc lập nếu đang chạy ở namespace khác không thay thế cho instance do AppLCM tạo.

### Service cho instance Minikube và Kong

`mec-hello-app.mf` là metadata package; bạn có thể viết thủ công file này, nhưng nó không khai báo Kubernetes Service. Service nằm trong `chart/mec-hello-app/templates/service.yaml`. Khi L20 cài chart, Helm tạo **cả Deployment và Service NodePort** trong namespace `default`; không cần `kubectl apply` một Service riêng. `values.yaml` đặt `service.nodePort: 30081` để URI upstream dùng lại được sau khi Pod đổi IP. Cổng này thuộc dải NodePort mặc định của Kubernetes; nếu cluster đã dùng 30081, đổi giá trị trong `values.yaml`, build lại CSAR và dùng cổng mới trong URI MEP. NodePort chỉ cung cấp đường vào app; nó không tự đăng ký service vào MEP.

Kong là container Docker riêng, nên cần gắn `kong-service` vào Docker network `minikube` bằng [Compose overlay](../../k8s-infra-guide/compose.mep-minikube.yaml). Khi đó Kong gọi được `http://minikube:30081/api/hello` qua DNS Docker; `minikube` ở đây là tên container node, không phải DNS Service trong Kubernetes. Chạy lệnh và kiểm tra kết nối ở [TESTING.md](../../k8s-infra-guide/TESTING.md#m1-mep--app-trong-k8s). Không đăng ký URI của Pod, `ClusterIP`, container Compose `mec-hello-app`, hay `kubectl port-forward` cho instance này.

Nếu đã cài package phiên bản cũ, L20 hiện tại vẫn dùng bản chart đã được upload/phân phối trước đó. Build lại CSAR → L19 lấy `packageId` **mới** → L31/L32 phân phối bản mới → L21 terminate instance cũ → L20 với `appInstanceId` mới và `packageId` mới → L22/`kubectl` kiểm tra Service `NodePort`. Không xóa instance cũ trước khi package mới phân phối xong. Plugin dùng tên Helm release cố định nên không thể chạy hai instance của chart này cùng lúc trong lab.

## 3. Chạy L19 trong Postman

1. Import `mecm-applcm-master/applcm-local/postman/applcm-api.postman_collection.json` và environment cùng thư mục. Lấy `mecmToken` từ User Management U02 và đặt `tenantId` bằng `userId` của chính token. Kiểm tra `lcmBase=http://127.0.0.1:38094/lcmcontroller`.
2. Trong folder **LCM Controller: package, instance, capability**, mở **L19 - Upload CSAR/ZIP package**. URL là `POST {{lcmBase}}/v2/tenants/{{tenantId}}/packages`.
3. Tab **Body → form-data**: field `package` chọn kiểu **File**, chọn `mec-apps/dist/mec-hello-app.csar`; `origin` kiểu **Text**, giá trị `MEPM`. Để `appId` và `packageId` **disabled** cho server tự sinh. Không tự thêm `Content-Type: application/json`; Postman phải tự tạo multipart boundary.
4. Tab **Authorization** để **No Auth**. Pre-request của collection tự thêm header `access_token: {{mecmToken}}`. Kiểm tra environment đang chọn đúng và token chưa hết hạn.
5. Send. Thành công kỳ vọng HTTP 200, body có `data.appId` và `data.packageId`. Post-response lưu `packageId` vào environment. Nếu Postman không lưu, chép thủ công từ body. L33 có thể dùng kiểm tra package đã lưu trong LCM.

Ví dụ dạng response (ID thật do server sinh, không chép các dấu `...` này):

```json
{
  "data": {
    "appId": "...",
    "packageId": "..."
  },
  "retCode": 0
}
```

HTTP 200 ở L19 chỉ xác nhận file được nhận, giải nén và đọc `.mf`; nó **chưa** xác nhận image, chart, AppD hay deploy thành công. Sau L19, dùng **L31** với `{"hostIp":["{{hostIp}}"],"origin":"MEPM"}`, rồi **L32** xem trạng thái phân phối. Chỉ khi L31 thành công mới chạy L20 với một `appInstanceId` UUID mới. Xem quy trình và kiểm tra workload ở `k8s-infra-guide/TESTING.md`.

Nếu L19 báo lỗi, kiểm tra: token/tenant khớp; field tên chính xác là `package`; file thực sự có đuôi `.csar`; `origin=MEPM`; ZIP có `.mf` tại gốc. Không chạy lại liên tục sau HTTP 200 vì mỗi lần không đặt `packageId` sẽ tạo một bản ghi package mới.
