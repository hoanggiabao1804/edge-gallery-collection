# 10 — User Management FE local

```mermaid
flowchart LR
    Browser["Browser / Postman<br/>127.0.0.1:38068"]
    subgraph FE["Compose user-mgmt-fe-local"]
        N["Nginx :8080<br/>Vue 2 static + API proxy"]
    end
    subgraph BE["Compose user-mgmt-local / network user-mgmt-local_user-mgmt"]
        Auth["user-mgmt-be :8067<br/>session login, CAPTCHA, user API"]
        Redis[("Redis<br/>CAPTCHA + session")]
        DB[("PostgreSQL<br/>users + roles")]
        Auth --> Redis
        Auth --> DB
    end
    MECM["AppLCM / AppRuleMgr"]
    Browser -->|"GET /, assets"| N
    Browser -->|"GET CAPTCHA, POST /login,<br/>GET login-info, POST users/list"| N
    N -->|"same-origin proxy"| Auth
    Auth -.->|"JWT qua U02, dùng trong Postman"| MECM
```

Browser dùng `AUTHSERVERSESSIONID` và `XSRF-TOKEN` trên origin `127.0.0.1:38068`. `mecmToken` của U02 là luồng API khác; UI quản lý user không tự chuyển token đó cho AppLCM/AppRuleMgr. MEPM FE hiện vẫn login qua AppLCM `name/key`; tích hợp SSO là phạm vi khác.
