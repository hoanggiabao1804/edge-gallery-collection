# 14 — AppStore BE và FE local

```mermaid
flowchart LR
    Browser["Browser / Postman<br/>localhost:38198"]
    subgraph Front["Compose appstore-fe-local"]
        FE["Nginx :8080<br/>Vue SPA + local login + proxy"]
    end
    subgraph Back["Compose appstore-local"]
        BE["appstore-be :8099<br/>applications, packages, orders"]
        DB[("PostgreSQL appstoredb")]
        Data[("appstore-data volume")]
        BE --> DB
        BE --> Data
    end
    UM["User Management BE :8067<br/>JWT APPSTORE_* + CSRF"]
    North["MECM North :8103"]
    Ext["ATP / file repository / third-system<br/>chưa đầy đủ trong lab"]
    Browser --> FE
    FE -->|"/health, /v1/accesstoken"| UM
    FE -->|"/mec-appstore/* + access_token"| BE
    BE -->|"MECM integration"| North
    BE -->|"token key + registry"| UM
    BE -.->|"các luồng test/publish cần"| Ext
```

AppStore FE local có form lấy JWT từ User Management vì SSO gateway gốc chưa chạy; các trang FE dùng `access_token` để gọi BE. `/mec/res/v2/error-info` hiện là JSON tương thích rỗng, không phải response-code service thật. `APPSTORE_*` role khác `MECM_*`. BE lưu gói/trạng thái riêng và có đường đến North; publish/test/deploy end-to-end còn tùy repository, ATP, quyền và dữ liệu thực. [BE](../appstore-be-master/appstore-local/README.md) · [FE](../appstore-fe-master/appstore-fe-local/README.md).
