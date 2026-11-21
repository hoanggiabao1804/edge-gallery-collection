# 13 — MECM AppO local

```mermaid
flowchart LR
    Client["Postman / MECM North<br/>localhost:38091"]
    subgraph APPO["Compose appo-local"]
        AppO["mecm-appo :8091<br/>Camunda orchestration"]
        DB[("PostgreSQL appodb")]
        Files[("packages volume")]
        AppO --> DB
        AppO --> Files
    end
    Inv["Inventory :8093<br/>MEPM + host lookup"]
    APM["APM :8092<br/>package lookup"]
    Proxy["mepm-proxy :8080<br/>MEPM endpoint trong Inventory"]
    LCM["AppLCM / ResController"]
    Rule["AppRuleMgr"]
    MEP["MEP MM5"]
    K8s["Minikube workload"]
    UM["User Management BE<br/>JWT + Service Center"]
    Client -->|"AO01 create; AO02 instantiate"| AppO
    AppO --> Inv
    AppO --> APM
    AppO --> Proxy
    AppO --> UM
    Proxy --> LCM
    Proxy --> Rule
    LCM --> MEP
    Rule --> MEP
    LCM --> K8s
```

AppO tạo và theo dõi instance bất đồng bộ; AO01/AO02 trả trạng thái điều phối, cần đối chiếu AO16/AO03 và Pod/Service trong Minikube. Nhóm AO22–AO46 là Resource Manager qua ResController/VIM; các thao tác OpenStack không thể chứng minh chỉ với Minikube. AppO không thay thế AppLCM, mà gọi xuống AppLCM/AppRuleMgr qua MEPM proxy. [Hướng dẫn AppO](../mecm-appo-master/appo-local/README.md).
