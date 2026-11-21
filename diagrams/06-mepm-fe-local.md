# 06 — Triển khai MECM MEPM FE local

```mermaid
flowchart LR
    Browser["Browser<br/>localhost:38200"]
    subgraph FE["Compose mepm-fe-local"]
        Nginx["Nginx :8200<br/>Vue SPA + reverse proxy"]
    end
    subgraph LCMNet["network applcm-local_applcm"]
        LC["lcmcontroller :8094"]
        RC["rescontroller :8098"]
    end
    subgraph RuleNet["network apprulemgr-local_apprulemgr"]
        ARM["apprulemgr :8096"]
    end
    MEP["MEP MM5 qua backend"]
    Browser -->|"GET /, login + API cùng origin"| Nginx
    Nginx -->|"/lcmcontroller/*"| LC
    Nginx -->|"/rescontroller/*"| RC
    Nginx -->|"/apprulemgr/*"| ARM
    LC -->|"MEP info / lifecycle"| MEP
    ARM -->|"AppD"| MEP
```

Nginx proxy ba prefix trên; FE không cần tham gia network MEP. Màn login hiện gọi `POST /lcmcontroller/v1/login` với `name/key` (legacy local flow). User Management BE và JWT MECM cho Postman không tự biến login FE thành SSO. Health `/healthz` chỉ xác nhận Nginx sống.
