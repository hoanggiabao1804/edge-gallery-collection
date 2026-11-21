# 05 — Triển khai User Management BE local

```mermaid
flowchart LR
    Client["Postman / tenant<br/>localhost:38067"]
    subgraph UMNet["Compose user-mgmt-local / network user-mgmt-local_user-mgmt"]
        BE["user-mgmt-be :8067<br/>JWT MECM/AppStore"]
        DB[("PostgreSQL usermgmtdb")]
        Redis[("Redis :6379")]
        SC["ServiceComb Service Center :30100"]
        Keys[("RSA key files .local/")]
        BE --> DB
        BE --> Redis
        BE --> SC
        BE --> Keys
    end
    LCM["AppLCM lcmcontroller + k8splugin"]
    ARM["AppRuleMgr"]
    Other["Inventory / North / APM / AppO / AppStore BE"]
    UserFE["User Management FE"]
    StoreFE["AppStore FE local login"]
    Client -->|"U01 CSRF; U02 access token"| BE
    Client -->|"JWT raw ở access_token"| LCM
    Client -->|"JWT raw ở access_token"| ARM
    Client -->|"JWT đúng role"| Other
    Keys -.->|"public.pem qua Compose auth overlay"| LCM
    Keys -.->|"public.pem qua Compose auth overlay"| ARM
    Other -->|"/oauth/token_key"| BE
    Other -->|"service registry"| SC
    UserFE -->|"session login + user API"| BE
    StoreFE -->|"/v1/accesstoken"| BE
```

`U02` trả `accessToken` và `userId`; dùng `userId` làm `tenantId` khi thử API MECM. AppLCM/AppRuleMgr được nối public key bằng `connect-mecm.sh`; các repo MECM/AppStore Java gọi User Management BE/Service Center theo cấu hình của từng Compose. Role `MECM_*` và `APPSTORE_*` quyết định API nào chấp nhận JWT, dù cùng issuer. MEPAuth phát token riêng cho Mp1. User Management FE dùng cookie session, còn AppStore FE local dùng JWT; MEPM FE vẫn có login legacy `name/key` qua AppLCM.
