# 08 — Tenant tạo node, đưa package lên và triển khai app

```mermaid
sequenceDiagram
    autonumber
    actor T as Tenant / Postman
    participant UM as User Management BE
    participant LCM as AppLCM lcmcontroller
    participant DB as AppLCM PostgreSQL
    participant ARM as AppRuleMgr
    participant MM5 as MEP MM5
    participant GW as MEP Kong / MEPAuth
    participant KP as AppLCM k8splugin
    participant K8s as Minikube API
    participant App as mec-hello-app Pod

    T->>UM: U01 health để lấy XSRF token
    T->>UM: U02 đăng nhập admin lab
    UM-->>T: mecmToken + userId
    Note over T,LCM: Dùng userId làm tenantId; gửi JWT raw trong header access_token
    T->>LCM: L08 tạo MEC host với hostIp = minikube ip, vim = k8s
    LCM->>DB: Lưu host
    LCM-->>T: Host đã đăng ký
    T->>LCM: L10 đọc lại host
    Note over T,KP: Export kubeconfig đã flatten bằng script k8s-infra-guide
    T->>LCM: L17 upload hostIp + configFile (multipart)
    LCM->>KP: Chuyển kubeconfig cho đúng tenantId/hostIp
    KP-->>LCM: Lưu vào k8s-artifacts volume
    LCM-->>T: Upload cấu hình thành công
    Note over T,K8s: Build image mec-hello-app:local, minikube image load, build CSAR mới
    T->>LCM: L19 upload CSAR
    LCM->>DB: Lưu packageId và metadata
    LCM-->>T: packageId
    T->>LCM: L31 phân phối package đến hostIp
    LCM->>KP: Phân phối chart/artifacts
    KP-->>LCM: Trạng thái phân phối
    LCM-->>T: Kiểm L32 package status
    Note over T,KP: Tạo appInstanceId UUID mới; CSAR đã chứa APPD/APPD.zip cho L20
    T->>LCM: L20 instantiate với tenantId, appInstanceId, packageId, hostIp
    LCM->>GW: PUT app auth config từ APPD/APPD.zip trong CSAR
    LCM->>KP: gRPC instantiate
    KP->>K8s: Helm install chart từ CSAR
    K8s->>App: Tạo Deployment, Pod và NodePort Service
    App-->>K8s: /health Ready
    KP-->>LCM: Kết quả tạo instance
    LCM-->>T: Kết quả L20
    T->>LCM: L22 đọc instance
    T->>K8s: kubectl kiểm Pod Ready và Service :30081
    opt Cần demo DNS và traffic rule trên MEP
        T->>ARM: AR02 tạo AppD DNS/traffic cho cùng appInstanceId
        ARM->>MM5: AppD create + poll task
        MM5-->>ARM: configResult SUCCESS
        ARM-->>T: AR03 đọc lại cấu hình
    end
```

Thứ tự cốt lõi: **U02 → L08 → L17 → L19 → L31 → L20 → L22**. L10 và L32 là bước kiểm tra giữa chặng. `appInstanceId` là UUID của instance/AppD; `packageId` do L19 cấp; `appId` trong bản ghi phân phối package không phải `appInstanceId`. CSAR đã chứa `APPD/APPD.zip` để L20 gửi cấu hình auth tới MEPAuth qua Kong. AR02 là thao tác riêng để cấu hình DNS/traffic qua MM5; nếu AppD đã tồn tại, dùng AR03/AR04 thay AR02.

Sơ đồ mô tả **đường thành công**. L20 còn phụ thuộc kubeconfig đúng cặp tenant/host, image đã load vào Minikube, CSAR chứa chart hợp lệ và MEP reachable. Kiểm chứng thực tế bằng `kubectl get deploy,pod,svc` và `GET http://<minikube-ip>:30081/api/hello`, không chỉ nhìn HTTP 200 của L20. Xem [K8s TESTING](../k8s-infra-guide/TESTING.md) để có từng request/bằng chứng.

Luồng này gọi **AppLCM trực tiếp**. Khi dùng Inventory/APM/AppO để quản lý package và điều phối instance, xem [sơ đồ 15](15-integrated-package-to-instance.md); không dùng `packageId` của L19 thay cho `appPackageId` của APM.
