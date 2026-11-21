# 12 — MECM APM local

```mermaid
flowchart LR
    Client["Postman / MECM North<br/>localhost:38092"]
    subgraph APMLocal["Compose apm-local"]
        APM["mecm-apm :8092<br/>onboard + package + sync"]
        DB[("PostgreSQL apmdb")]
        Files[("packages volume<br/>/usr/app/packages")]
        APM --> DB
        APM --> Files
    end
    subgraph InventoryNet["network inventory-local_inventory"]
        Inv["Inventory :8093<br/>host, MEPM, repo metadata"]
        Proxy["mepm-proxy :8080"]
        Store["AppStore BE :8099<br/>nếu onboard từ AppStore"]
    end
    LCM["AppLCM qua MEPM proxy"]
    UM["User Management BE<br/>JWT + Service Center"]
    Client -->|"AP01 CSAR upload hoặc AP03 onboard"| APM
    APM --> Inv
    APM --> Proxy
    APM -.->|"khi AP03 dùng AppStore record"| Store
    Proxy --> LCM
    APM --> UM
```

APM dùng package ID, database và volume **riêng**, không phải L19 `packageId` của AppLCM. `PUSH_IMAGE=false` trong lab nên APM không đẩy image vào registry; image demo phải `minikube image load` theo [K8s guide](../k8s-infra-guide/README.md). AP01/AP03 cần Inventory có MEPM/host, token hợp lệ và gói đúng định dạng; HTTP health 200 chưa chứng minh phân phối thành công. [Hướng dẫn APM](../mecm-apm-master/apm-local/README.md).
