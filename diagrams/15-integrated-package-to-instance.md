# 15 — Luồng package và instance qua Inventory, APM, AppO

```mermaid
sequenceDiagram
    autonumber
    actor T as Tenant / Postman
    participant UM as User Management
    participant Store as AppStore BE
    participant Inv as Inventory + MEPM proxy
    participant APM as MECM APM
    participant AppO as MECM AppO
    participant LCM as AppLCM + k8splugin
    participant K8s as Minikube
    participant MEP as MEP MM5 + Mp1

    T->>UM: U02 lấy JWT MECM và tenantId
    T->>Inv: I36 đăng ký MEPM proxy; I22 tạo MEC host
    Inv->>LCM: Đồng bộ MEC host qua proxy nếu API yêu cầu
    T->>LCM: L17 upload kubeconfig đúng tenantId/hostIp
    T->>K8s: Load image mec-hello-app:local
    alt CSAR upload trực tiếp vào APM
        T->>APM: AP01 upload CSAR
    else Gói đã có trên AppStore
        T->>Store: Chuẩn bị/publish gói bằng quyền APPSTORE_*
        T->>APM: AP03 onboard gói từ AppStore
        APM->>Store: Lấy package theo metadata/repository
    end
    APM->>Inv: Tra cứu MEPM, host và repo
    APM->>LCM: Phân phối package đến MEPM theo cấu hình
    APM-->>T: appPackageId của APM; kiểm trạng thái AP13/AP14
    T->>AppO: AO01 tạo app instance với appPackageId APM
    AppO->>Inv: Tìm host và MEPM proxy
    AppO->>APM: Đọc package
    AppO-->>T: appInstanceId; kiểm AO16/AO03
    T->>AppO: AO02 instantiate
    AppO->>LCM: Gọi lifecycle qua MEPM proxy
    LCM->>K8s: Helm tạo Deployment + Service
    LCM->>MEP: App auth / AppD qua MM5 theo package
    T->>K8s: Kiểm Pod Ready + NodePort HTTP
    T->>MEP: P02 đăng ký service; P12 subscription bằng consumer riêng
```

Đây là **đường tích hợp cần kiểm chứng từng chặng**, không phải kết quả đã được chứng minh end-to-end trong lab. AP01 và AP03 là hai cách đưa package vào APM; `appPackageId` của APM **không tự tương đương** `packageId` từ L19 của AppLCM. Nếu chọn luồng trực tiếp AppLCM, dùng [sơ đồ 08](08-tenant-onboarding-and-deploy.md): L19 → L31 → L20, không trộn ID của APM. Tạo Pod/NodePort là công việc của AppLCM/k8splugin, còn P02 chỉ đăng ký metadata service trên MEP. MEP service/subscription chi tiết ở [sơ đồ 09](09-service-registration-and-consumption.md).

North có thể làm façade cho một số API package/host; sơ đồ trên dùng endpoint APM/AppO trực tiếp để chỉ rõ trách nhiệm. Các bước AppStore publish/test còn phụ thuộc ATP/repository/third-system chưa hoàn chỉnh; nếu dùng demo MEC hello tối thiểu, đi theo luồng AppLCM trực tiếp đã mô tả trong [K8s TESTING](../k8s-infra-guide/TESTING.md).
