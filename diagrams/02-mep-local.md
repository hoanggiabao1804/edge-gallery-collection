# 02 — Triển khai MEP local

```mermaid
flowchart LR
    Client["Postman / app consumer<br/>localhost:8000 hoặc :28443"]
    MEPM["AppLCM + AppRuleMgr<br/>network mep-local_mep"]
    subgraph Net["Compose mep-local / network mep-local_mep"]
        Migration["kong-migrations<br/>job một lần"]
        K["kong-service<br/>proxy :8000/:8443, admin :8001"]
        Auth["mepauth :8090"]
        MM5["mep-mm5 Nginx :80"]
        Server["mepserver :8088<br/>Mp1 + MM5 handlers"]
        PG[("PostgreSQL Kong DB")]
        Etcd[("Embedded etcd<br/>mepserver-data")]
        ES[("Elasticsearch logs")]
        DNS["dns-server<br/>REST :8080 / DNS :8053"]
        NTP["mep-ntp Chrony"]
        EdgeHC["healthcheck edge :32759"]
        CenterHC["healthcheck-m center :9529"]
        Migration -->|"schema migration"| PG
        K --> PG
        K -->|"token"| Auth
        K -->|"Mp1"| Server
        Auth -->|"Kong Admin API"| K
        MM5 -->|"proxy MM5"| Server
        Server --> Etcd
        Server --> ES
        Server --> DNS
        Server --> NTP
        EdgeHC --> MM5
    end
    Client --> K
    MEPM --> MM5
    CenterHC -.->|"nếu cấu hình kết nối"| Inventory["Inventory :8093<br/>Compose inventory-local"]
    EdgeHC -.->|"LCM health nếu cấu hình"| MEPM
```

`mep-mm5` là proxy tương thích hostname; logic MM5 nằm trong MEPServer. `kong-migrations` khởi tạo/nâng schema DB Kong, không chạy dài hạn. Inventory đã có stack riêng nhưng `healthcheck-m` không tự tham gia Docker network Inventory; `INVENTORY_URL`/đường mạng phải cấu hình và kiểm tra trước khi khẳng định C02 end-to-end. [MEP walkthrough](../mep-master/mep-local/DEPLOYMENT-WALKTHROUGH.md) giải thích Compose/Dockerfile.
