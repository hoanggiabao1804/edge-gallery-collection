# 11 — Inventory và MECM North local

```mermaid
flowchart LR
    Client["Postman / MECM caller<br/>:38093 Inventory; :38103 North"]
    UM["User Management BE<br/>JWT + Service Center"]
    APM["APM :8092"]
    AppO["AppO :8091"]
    Store["AppStore BE :8099"]
    subgraph InvNet["Compose inventory-local / network inventory-local_inventory"]
        Inv["inventory :8093<br/>MEPM / host / AppD / repo records"]
        North["mecm-north :8103<br/>northbound package/host APIs"]
        Proxy["mepm-proxy :8080<br/>Nginx bridge"]
        DB[("PostgreSQL inventorydb + northdb")]
        Inv --> DB
        North --> DB
        North --> Inv
        Inv --> Proxy
        North --> APM
        North --> AppO
        North --> Store
    end
    subgraph MepmNet["MEPM backends / external Docker networks"]
        LCM["AppLCM :8094 + ResController :8098"]
        Rule["AppRuleMgr :8096"]
    end
    Client --> Inv
    Client --> North
    Inv -->|"token-key / registry"| UM
    North -->|"token-key / registry"| UM
    Proxy -->|"/lcmcontroller, /rescontroller"| LCM
    Proxy -->|"/apprulemgr"| Rule
```

`mepm-proxy` thuộc Compose Inventory, nối network của AppLCM và AppRuleMgr. Khi đăng ký MEPM bằng I36, `mepmIp` là **IP nội bộ của proxy** và `mepmPort=8080`; khác `hostIp` của Minikube. IP proxy có thể đổi khi recreate, nên [get-mepm-ip.sh](../mecm-inventory-master/inventory-local/get-mepm-ip.sh) cần chạy lại và bản ghi tương ứng phải kiểm tra. North được cấu hình DNS APM/AppO/AppStore BE trên network Inventory; khởi động các repo đó sau Inventory rồi kiểm tra kết nối thực. [Hướng dẫn Inventory](../mecm-inventory-master/inventory-local/README.md).
