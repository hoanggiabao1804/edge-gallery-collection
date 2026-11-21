# 09 — Đăng ký, khám phá, sử dụng service và subscription

```mermaid
sequenceDiagram
    autonumber
    actor Operator as Tenant / Postman
    participant Provider as Provider mec-hello-app
    participant Consumer as Consumer app / callback receiver
    participant Auth as MEPAuth
    participant Kong as MEP Kong
    participant MEP as MEPServer Mp1
    participant Node as Minikube NodePort :30081

    Note over Operator,MEP: Provider và consumer có appInstanceId, AK/SK và token MEP riêng
    Operator->>Auth: A03 cấp/cập nhật credential provider nếu cần
    Operator->>Kong: A02 request đã ký bằng provider AK/SK
    Kong->>Auth: Chuyển /mep/token
    Auth-->>Operator: Provider MEP access token
    Operator->>Auth: A03 cấp/cập nhật credential consumer nếu cần
    Operator->>Kong: A02 request đã ký bằng consumer AK/SK
    Kong->>Auth: Chuyển /mep/token
    Auth-->>Operator: Consumer MEP access token
    Note over Consumer,MEP: Callback URL phải là URL mà MEPServer gọi được
    Consumer->>Kong: P12 tạo SerAvailability subscription bằng consumer appId/token
    Kong->>MEP: Chuyển P12
    MEP-->>Consumer: subscriptionId
    Note over Operator,Node: L20 đã tạo Pod Ready + Service NodePort trước P02
    Operator->>Kong: P02 đăng ký mec-hello-app bằng provider appId/token
    Kong->>MEP: Lưu service và upstream minikube:30081/api/hello
    MEP-->>Operator: serInstanceId = serviceId, URI endpoint
    opt callback reachable và filter khớp
        MEP-->>Consumer: POST SerAvailability notification
    end
    Consumer->>Kong: P07 khám phá service bằng consumer token
    Kong->>MEP: Query Mp1 service discovery
    MEP-->>Consumer: serviceId + URI endpoint
    opt MEP trả gateway URI và Kong đã có route động
        Consumer->>Kong: GET gateway URL với token MEP hợp lệ
        Kong->>Node: Proxy HTTP qua network minikube
        Node->>Provider: GET /api/hello
        Provider-->>Consumer: Hello from a MEC app
    end
    opt muốn phát sinh sự kiện mới
        Operator->>Kong: P05 cập nhật service bằng provider token
        Kong->>MEP: Cập nhật service
        MEP-->>Consumer: POST notification nếu filter khớp
    end
```

**P12 phải dùng `appId` của consumer**, không dùng ID của `mec-hello-app`; P03 là đường truy vấn gắn với app owner nên consumer có thể bị 401, còn P07 là đường khám phá phù hợp. Tạo P12 trước P02 để quan sát sự kiện đăng ký; nếu P02 đã chạy, dùng P05 đổi service rồi chờ notification. Callback receiver cần URL mà MEP gọi được; Postman đơn thuần không phải HTTP callback server.

P02 đăng ký metadata service; việc Pod và NodePort tồn tại do L20. Endpoint `minikube:30081` chỉ là địa chỉ upstream mà Kong có thể truy cập. Chỉ gọi qua Kong khi MEP thực sự tạo route và trả gateway URI; nếu P02/P07 vẫn trả URI upstream, cần kiểm tra cấu hình route và quyền trước khi tuyên bố đã truy cập **qua** Kong. [MEP checklist](../mep-master/mep-local/API-TEST-CHECKLIST.md) và [K8s TESTING](../k8s-infra-guide/TESTING.md) có request cụ thể.
