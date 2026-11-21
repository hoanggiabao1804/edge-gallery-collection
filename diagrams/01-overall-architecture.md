# 01 — Kiến trúc liên kết các repo trong lab

```mermaid
flowchart LR
    Tenant["Tenant / Postman / browser"]
    subgraph Host["Máy host — các Docker Compose project"]
        subgraph Identity["User Management"]
            UMFE["User Management FE :38068"]
            UM["User Management BE :38067<br/>JWT + Service Center"]
            UMFE -->|"session / CAPTCHA / user API"| UM
        end
        subgraph Edge["MEP local"]
            Kong["Kong gateway :8000/:28443"]
            Auth["MEPAuth"]
            MEP["MEPServer + MM5"]
            Kong --> Auth
            Kong --> MEP
        end
        subgraph Platform["MECM / MEPM services"]
            North["MECM North :38103"]
            Inv["Inventory :38093"]
            APM["APM :38092"]
            AppO["AppO :38091"]
            LCM["AppLCM :38094<br/>ResController :38098<br/>k8splugin + osplugin"]
            Rule["AppRuleMgr :38096"]
            Proxy["mepm-proxy :8080<br/>Inventory Compose"]
            Web["MEPM FE :38200"]
            North --> Inv
            North --> APM
            North --> AppO
            APM --> Inv
            AppO --> Inv
            AppO --> APM
            Inv --> Proxy
            AppO --> Proxy
            Proxy --> LCM
            Proxy --> Rule
            Web -->|"chỉ ba API legacy"| LCM
            Web --> Rule
        end
        subgraph Store["AppStore"]
            StoreFE["AppStore FE :38198"]
            StoreBE["AppStore BE :38099"]
            StoreFE -->|"/mec-appstore/*"| StoreBE
            StoreBE --> North
        end
    end
    subgraph Mini["Minikube — MEC host K8s"]
        KAPI["Kubernetes API"]
        Node["MEC app Deployment + NodePort :30081"]
        KAPI --> Node
    end
    Tenant --> UMFE
    Tenant --> Web
    Tenant --> StoreFE
    Tenant -->|"Mp1 / MEP token"| Kong
    UM -.->|"JWT: public key hoặc token-key"| North
    UM -.-> APM
    UM -.-> AppO
    UM -.-> LCM
    UM -.-> Rule
    UM -.-> StoreBE
    StoreFE -->|"JWT login"| UM
    LCM -->|"MM5 / lifecycle"| MEP
    Rule -->|"AppD qua MM5"| MEP
    LCM -->|"Helm qua k8splugin"| KAPI
    Kong -->|"HTTP qua network minikube"| Node
```

Các cổng ghi trên service là **cổng host mặc định**, trừ `mepm-proxy :8080` là cổng **nội bộ Docker**. Mỗi Compose project có DB riêng; sơ đồ gộp các DB để tập trung vào lời gọi giữa repo. `mepm-proxy` là endpoint nội bộ để Inventory/AppO đến AppLCM và AppRuleMgr; nó không phải MEPM FE. AppStore FE dùng User Management JWT; MEPM FE legacy hiện chỉ proxy AppLCM/ResController/AppRuleMgr, chưa kết nối trực tiếp Inventory/APM/AppO/AppStore. MEP token cho Mp1 khác MECM/AppStore JWT.

Đường Minikube cần các override trong [hướng dẫn K8s](../k8s-infra-guide/README.md). NodePort chỉ xuất hiện khi Helm/AppLCM tạo instance. AppStore BE → North và AppO/APM là **đường tích hợp đã cấu hình**, chưa có bằng chứng mọi bước publish/onboard/deploy qua đó thành công; xem [sơ đồ luồng tích hợp](15-integrated-package-to-instance.md). Xem [thứ tự khởi động](../README.md).
