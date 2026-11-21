# Sơ đồ triển khai EdgeGallery local

Các file chứa **mã Mermaid** trong khối `mermaid`, xem bằng Markdown Preview hoặc Mermaid Live Editor. Chúng mô tả các Compose project và Minikube của lab này, **không phải topology production chuẩn**. [README gốc](../README.md) ghi thứ tự khởi động.

| Sơ đồ | Mục đích |
|---|---|
| [01 — Tổng thể](01-overall-architecture.md) | Ranh giới tất cả repo đã triển khai, các chiều gọi chính |
| [02 — MEP local](02-mep-local.md) | Kong, MEPAuth, MEPServer/MM5, DNS, NTP, health và migration |
| [03 — AppLCM local](03-applcm-local.md) | Controller, K8s/OpenStack plugin, DB, MEP và Kubernetes API |
| [04 — AppRuleMgr local](04-apprulemgr-local.md) | AppD CRUD, đồng bộ và MM5 |
| [05 — User Management BE](05-user-mgmt-local.md) | JWT, Service Center và các nhóm consumer |
| [06 — MEPM FE](06-mepm-fe-local.md) | Browser, Nginx và ba proxy backend legacy |
| [07 — K8s infra](07-k8s-infra.md) | Minikube, kubeconfig, Helm, Pod và NodePort |
| [08 — Tenant đưa app lên node trực tiếp](08-tenant-onboarding-and-deploy.md) | Luồng AppLCM L08/L17/L19/L31/L20/L22 |
| [09 — MEP service và subscription](09-service-registration-and-consumption.md) | P02, P07, P12, gateway và callback |
| [10 — User Management FE](10-user-mgmt-fe-local.md) | Vue/Nginx, session, CSRF và BE |
| [11 — Inventory + North](11-inventory-north-local.md) | Inventory, North, MEPM proxy, DB và backend liên quan |
| [12 — APM](12-apm-local.md) | Package onboarding, volume và phân phối |
| [13 — AppO](13-appo-local.md) | Orchestration, Inventory/APM, AppLCM/AppRuleMgr |
| [14 — AppStore BE + FE](14-appstore-local.md) | UI, JWT, AppStore BE, North và dependency còn thiếu |
| [15 — Package → instance qua APM/AppO](15-integrated-package-to-instance.md) | Luồng tích hợp cần kiểm chứng từng chặng, khác luồng AppLCM trực tiếp |

**Ranh giới quan trọng:**

- Minikube chứa workload MEC app; MEP, MEPM/MECM, User Management và AppStore ở các Compose project trên host. Chỉ `k8splugin` và Kong được nối vào network `minikube` bằng override khi cần.
- User Management FE dùng browser session; AppStore FE local dùng JWT User Management có role `APPSTORE_*`; MEPM FE hiện dùng login legacy AppLCM. MEPAuth cấp token riêng cho Mp1.
- `mepm-proxy` do Inventory chạy là điểm đến backend AppLCM/AppRuleMgr, không phải giao diện MEPM FE. `mepmIp` của proxy khác `hostIp` của Minikube.
- Luồng AppLCM trực tiếp ở 08 và luồng APM/AppO ở 15 có package ID thuộc các service khác nhau. Không thay thế ID của luồng này vào API của luồng kia.
- `osplugin` vẫn chạy nhưng không có OpenStack cloud trong lab. AppStore publish/test còn phụ thuộc repository, ATP và các service ngoài đã ghi trong tài liệu BE. Các sơ đồ chỉ rõ kết nối **đã cấu hình**, không tự khẳng định mọi API end-to-end đã được kiểm chứng.

Mũi tên liền là lời gọi/đường dữ liệu trong cấu hình; mũi tên nét đứt là file cấu hình, bước thủ công hoặc đường có điều kiện. Cổng trong sơ đồ cần đọc cùng ghi chú của file: đa số là cổng host, nhưng một số cổng chỉ nội bộ Docker. Khi Compose hoặc luồng auth thay đổi, cập nhật file liên quan và sơ đồ tổng thể.
