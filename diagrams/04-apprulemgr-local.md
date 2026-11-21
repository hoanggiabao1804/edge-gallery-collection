# 04 — Triển khai MECM AppRuleMgr local

```mermaid
flowchart LR
    Client["Postman / MEPM FE<br/>localhost:38096"]
    Public["JWT public key<br/>User Management"]
    subgraph Rule["Compose apprulemgr-local / network apprulemgr-local_apprulemgr"]
        ARM["apprulemgr :8096<br/>AR01–AR07"]
        DB[("PostgreSQL :5432<br/>apprulemgrdb")]
        ARM -->|"record AppD, sync state"| DB
    end
    subgraph MEP["Compose mep-local / network mep-local_mep"]
        MM5["mep-mm5.mep :80<br/>Nginx proxy"]
        Server["MEPServer :8088<br/>AppD task handlers"]
        DNS["dns-server<br/>DNS records"]
        MM5 --> Server
        Server --> DNS
    end
    Client -->|"AR02/03/04/05 + access_token"| ARM
    ARM -->|"HTTP MM5 AppD CRUD + poll task"| MM5
    Public -.->|"Compose auth overlay"| ARM
```

`AR02/AR04/AR05` điều phối AppD và đợi task MEP, sau đó lưu record đồng bộ riêng. `AR06/AR07` đọc trạng thái đồng bộ; chúng không tạo workload. DNS/traffic rule được MEP xử lý; muốn chứng minh tác động dataplane cần kiểm thêm DNS/network ngoài phản hồi CRUD. `AR02` không tạo app instance hay Mp1 service.
