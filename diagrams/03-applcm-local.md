# 03 — Triển khai MECM AppLCM local

```mermaid
flowchart LR
    Client["Postman / MEPM FE<br/>localhost:38094, :38098"]
    MEP["MEP local<br/>mep-mm5.mep:80"]
    subgraph AppLCM["Compose applcm-local / network applcm-local_applcm"]
        LC["lcmcontroller :8094<br/>host, package, instance"]
        RC["rescontroller :8098<br/>resource endpoints"]
        KP["k8splugin gRPC :8095<br/>Helm deploy"]
        OP["osplugin gRPC :8234<br/>OpenStack adapter"]
        DB[("PostgreSQL :5432<br/>4 logical DBs")]
        PV[("lcm-packages volume")]
        AV[("k8s-artifacts volume<br/>kubeconfig + artifacts")]
        LC -->|"gRPC"| KP
        LC -->|"gRPC"| OP
        RC -->|"gRPC"| KP
        RC -->|"gRPC"| OP
        LC --> DB
        RC --> DB
        KP --> DB
        OP --> DB
        LC --> PV
        KP --> AV
    end
    subgraph Mini["Minikube / network minikube"]
        API["Kubernetes API :8443"]
        Work["Deployment + Service<br/>tạo bởi Helm"]
        API --> Work
    end
    Client --> LC
    Client --> RC
    LC -->|"MM5: query / lifecycle"| MEP
    LC -->|"Kong: PUT app auth config"| Gateway["MEP Kong mep-api-gw.mep:8000"]
    KP -->|"compose.applcm-minikube.yaml"| API
    Public["JWT public key<br/>User Management"] -.->|"Compose auth overlay"| LC
    Public -.->|"Compose auth overlay"| KP
```

`L08` lưu host, `L17` chuyển kubeconfig cho K8s plugin, `L19` nhận CSAR, `L31` phân phối package, `L20` tạo instance và `L22` đọc trạng thái. `osplugin` vẫn chạy nhưng lab không có OpenStack cloud. Public key là cấu hình lúc khởi động, không phải HTTP request sang User Management.
