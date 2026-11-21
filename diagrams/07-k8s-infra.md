# 07 — Hạ tầng Minikube và MEC hello app

```mermaid
flowchart LR
    Build["mec-apps<br/>Docker image + CSAR chart"]
    Host["Host CLI / Postman"]
    subgraph Docker["Docker trên host"]
        KP["AppLCM k8splugin<br/>network applcm + minikube"]
        Kong["MEP Kong<br/>network mep + minikube"]
    end
    subgraph Mini["Minikube Docker driver / network minikube"]
        API["Kubernetes API :8443"]
        subgraph Default["namespace default / instance do L20 tạo"]
            Helm["Helm release"]
            Deploy["Deployment"]
            SVC["Service NodePort<br/>:30081 → :8080"]
            Pod["mec-hello-app Pod<br/>GET /health, /api/hello"]
            Helm --> Deploy
            Helm --> SVC
            Deploy --> Pod
            SVC --> Pod
        end
        subgraph Smoke["namespace k8s-infra-test"]
            TestPod["Smoke Pod/Service<br/>manifest riêng"]
        end
        API --> Helm
        API --> TestPod
    end
    Host -->|"minikube image load"| Build
    Build -.->|"image mec-hello-app:local vào node"| Mini
    Host -->|"L17 upload kubeconfig"| KP
    Host -->|"L19 CSAR, L31, L20 qua LCM"| KP
    KP -->|"Helm qua Kubernetes API"| API
    Kong -->|"HTTP minikube:30081/api/hello"| SVC
    Host -.->|"kubectl port-forward :18083 chỉ smoke"| TestPod
```

Service NodePort là template trong CSAR và xuất hiện khi **L20 thành công**. `compose.applcm-minikube.yaml` thêm network cho K8s plugin; `compose.mep-minikube.yaml` thêm network cho Kong. Pod không tự truy cập `mep-api-gw.mep`; app/agent muốn chủ động đăng ký MEP cần cấu hình chiều mạng ngược. `kubectl port-forward` của smoke không phải endpoint cho Mp1.
