# Checklist API để map sang Postman

Nguồn route: `lcmcontroller/routers/commentsRouter_controllers.go` và `rescontroller/routers/commentsRouter_controllers.go` (route được đăng ký thực tế), với prefix `/lcmcontroller` hoặc `/rescontroller`. Mỗi cặp method/path có một ID riêng: **L01–L35** thuộc module `lcmcontroller`, **R01–R25** thuộc module `rescontroller`; tổng cộng 60 request. Trong các bảng dưới, ghép `{{lcmBase}}` hoặc `{{resourceBase}}` phía trước path; đổi tham số dạng `:tenantId` hay `:hostIp` thành biến Postman `{{tenantId}}` hay `{{hostIp}}`. Base URL mặc định: `http://127.0.0.1:38094/lcmcontroller`, `http://127.0.0.1:38098/rescontroller`. Các biến `{{tenantId}}`, `{{hostIp}}`, `{{packageId}}`, `{{appInstanceId}}`, `{{flavorId}}`, `{{networkId}}`, `{{securityGroupId}}`, `{{securityGroupRuleId}}`, `{{imageId}}`, `{{serverId}}` phải là ID thật từ hệ thống của bạn.

Trạng thái: **local** = kiểm được ngay với MEP đang chạy; **MECM** = cần dữ liệu host/tenant và thông tin xác thực MECM; **hạ tầng** = ngoài MECM còn cần Kubernetes/OpenStack; **ghi** = thay đổi dữ liệu, chỉ chạy khi có payload hợp lệ và chủ đích. `access_token` của MECM khác token `mep-agent/v1/token`; không tái sử dụng token agent. Một số route có thể dùng credential `name`/`key` của LCM theo source, nhưng không nên gửi credential tùy tiện.

## Module `lcmcontroller`: health, MEP và host (L01–L16)

Các route HTTP dưới do module `lcmcontroller` đăng ký. Cột Controller chỉ rõ handler xử lý trong module.

| ID | Method | Path | Controller | Mục đích | Điều kiện |
|---|---|---|---|---|---|
| L01 | GET | `/v1/health` | `LcmController` | Health LCM | local |
| L02 | GET | `/v1/mep/services` | `MepController` | Proxy danh sách service MEP | local |
| L03 | GET | `/v1/mep/kong_log` | `MepController` | Proxy thống kê Kong MEP | local |
| L04 | GET | `/v1/mep/subscribe_statistic` | `MepController` | Proxy thống kê subscription MEP | local |
| L05 | GET | `/v1/hosts/:hostIp/packages/:packageId/status` | `LcmController` | Trạng thái package trên host | MECM, hạ tầng |
| L06 | POST | `/v1/login` | `LcmController` | Login LCM bằng credential được tạo trong DB | MECM |
| L07 | POST | `/v1/password` | `LcmController` | Đổi key LCM | MECM, ghi |
| L08 | POST | `/v1/tenants/:tenantId/hosts` | `MecHostController` | Thêm MEC host | MECM, ghi |
| L09 | PUT | `/v1/tenants/:tenantId/hosts` | `MecHostController` | Sửa MEC host | MECM, ghi |
| L10 | GET | `/v1/tenants/:tenantId/hosts` | `MecHostController` | Danh sách host tenant | MECM |
| L11 | GET | `/v1/hosts` | `MecHostController` | Danh sách host admin dùng chung (patch local) | MECM |
| L12 | DELETE | `/v1/tenants/:tenantId/hosts/:hostIp` | `MecHostController` | Xóa host | MECM, ghi |
| L13 | GET | `/v1/tenants/:tenantId/app_instances` | `MecHostController` | Danh sách instance | MECM |
| L14 | DELETE | `/v1/tenants/:tenantId/app_instances/batchTerminate` | `MecHostController` | Terminate nhiều instance | MECM, hạ tầng, ghi |
| L15 | GET | `/v1/hosts/sync_updated` | `MecHostController` | Đồng bộ host cập nhật | MECM |
| L16 | GET | `/v1/hosts/sync_deleted` | `MecHostController` | Đồng bộ host xóa | MECM |

## Module `lcmcontroller`: package, instance, capability (L17–L35)

Nhóm này do `LcmControllerV2` trong module `lcmcontroller` xử lý.

| ID | Method | Path | Controller | Mục đích | Điều kiện |
|---|---|---|---|---|---|
| L17 | POST | `/v2/tenants/:tenantId/configuration` | `LcmControllerV2` | Upload cấu hình package | MECM, ghi, multipart/file theo API |
| L18 | DELETE | `/v2/tenants/:tenantId/configuration` | `LcmControllerV2` | Xóa cấu hình package | MECM, ghi |
| L19 | POST | `/v2/tenants/:tenantId/packages` | `LcmControllerV2` | Upload CSAR/ZIP package | MECM, ghi, multipart/file |
| L20 | POST | `/v2/tenants/:tenantId/app_instances/:appInstanceId/instantiate` | `LcmControllerV2` | Tạo instance | MECM, hạ tầng, ghi |
| L21 | POST | `/v2/tenants/:tenantId/app_instances/:appInstanceId/terminate` | `LcmControllerV2` | Dừng instance | MECM, hạ tầng, ghi |
| L22 | GET | `/v2/tenants/:tenantId/app_instances/:appInstanceId` | `LcmControllerV2` | Query instance | MECM |
| L23 | GET | `/v2/tenants/:tenantId/hosts/:hostIp/kpi` | `LcmControllerV2` | KPI host từ Prometheus | MECM, Prometheus |
| L24 | GET | `/v2/tenants/:tenantId/hosts/:hostIp/mep_capabilities` | `LcmControllerV2` | Capability MEP trên host | MECM, MEP/host |
| L25 | GET | `/v2/tenants/:tenantId/hosts/:hostIp/mep_capabilities/:capabilityId` | `LcmControllerV2` | Một capability | MECM, MEP/host |
| L26 | GET | `/v2/tenants/:tenantId/app_instances/:appInstanceId/workload/events` | `LcmControllerV2` | Workload events | MECM, hạ tầng |
| L27 | GET | `/v2/tenants/:tenantId/app_instances/sync_updated` | `LcmControllerV2` | Sync instance cập nhật | MECM |
| L28 | GET | `/v2/tenants/:tenantId/app_instances/sync_deleted` | `LcmControllerV2` | Sync instance xóa | MECM |
| L29 | DELETE | `/v2/tenants/:tenantId/packages/:packageId` | `LcmControllerV2` | Xóa package | MECM, ghi |
| L30 | DELETE | `/v2/tenants/:tenantId/packages/:packageId/hosts/:hostIp` | `LcmControllerV2` | Xóa package khỏi host | MECM, hạ tầng, ghi |
| L31 | POST | `/v2/tenants/:tenantId/packages/:packageId` | `LcmControllerV2` | Phân phối package | MECM, hạ tầng, ghi |
| L32 | GET | `/v2/tenants/:tenantId/packages/:packageId` | `LcmControllerV2` | Trạng thái phân phối package | MECM |
| L33 | GET | `/v2/tenants/:tenantId/packages` | `LcmControllerV2` | Danh sách/trạng thái package | MECM |
| L34 | GET | `/v2/tenants/:tenantId/packages/sync_updated` | `LcmControllerV2` | Sync package cập nhật | MECM |
| L35 | GET | `/v2/tenants/:tenantId/packages/sync_deleted` | `LcmControllerV2` | Sync package xóa | MECM |

## Module `rescontroller`: OpenStack/Kubernetes resources (R01–R25)

Các route HTTP dưới do module `rescontroller` đăng ký. Hai module `k8splugin` và `osplugin` chỉ cung cấp gRPC nội bộ, không có endpoint REST để gọi trực tiếp bằng Postman.

Mọi route dưới có prefix `{{resourceBase}}`; health chạy được ngay, các route còn lại phụ thuộc MEC host/VIM và plugin thật. Không gửi body `{}` như payload hợp lệ cho thao tác ghi; xem `@Param` trong controller tương ứng để tạo body đúng với backend.

| ID | Method | Path | Controller | Mục đích | Điều kiện |
|---|---|---|---|---|---|
| R01 | GET | `/v1/health` | `FlavorController` | Health Resource | local |
| R02 | POST | `/v1/tenants/:tenantId/hosts/:hostIp/flavors` | `FlavorController` | Tạo flavor | MECM, hạ tầng, ghi |
| R03 | GET | `/v1/tenants/:tenantId/hosts/:hostIp/flavors` | `FlavorController` | Liệt kê flavor | MECM, hạ tầng |
| R04 | GET | `/v1/tenants/:tenantId/hosts/:hostIp/flavors/:flavorId` | `FlavorController` | Đọc flavor | MECM, hạ tầng |
| R05 | DELETE | `/v1/tenants/:tenantId/hosts/:hostIp/flavors/:flavorId` | `FlavorController` | Xóa flavor | MECM, hạ tầng, ghi |
| R06 | POST | `/v1/tenants/:tenantId/hosts/:hostIp/networks` | `NetworkController` | Tạo network | MECM, hạ tầng, ghi |
| R07 | GET | `/v1/tenants/:tenantId/hosts/:hostIp/networks` | `NetworkController` | Liệt kê network | MECM, hạ tầng |
| R08 | GET | `/v1/tenants/:tenantId/hosts/:hostIp/networks/:networkId` | `NetworkController` | Đọc network | MECM, hạ tầng |
| R09 | DELETE | `/v1/tenants/:tenantId/hosts/:hostIp/networks/:networkId` | `NetworkController` | Xóa network | MECM, hạ tầng, ghi |
| R10 | POST | `/v1/tenants/:tenantId/hosts/:hostIp/securityGroups` | `SecurityGroupController` | Tạo security group | MECM, hạ tầng, ghi |
| R11 | GET | `/v1/tenants/:tenantId/hosts/:hostIp/securityGroups` | `SecurityGroupController` | Liệt kê security group | MECM, hạ tầng |
| R12 | GET | `/v1/tenants/:tenantId/hosts/:hostIp/securityGroups/:securityGroupId` | `SecurityGroupController` | Đọc security group | MECM, hạ tầng |
| R13 | DELETE | `/v1/tenants/:tenantId/hosts/:hostIp/securityGroups/:securityGroupId` | `SecurityGroupController` | Xóa security group | MECM, hạ tầng, ghi |
| R14 | POST | `/v1/tenants/:tenantId/hosts/:hostIp/securityGroups/:securityGroupId/securityGroupRules` | `SecurityGroupController` | Tạo security group rule | MECM, hạ tầng, ghi |
| R15 | DELETE | `/v1/tenants/:tenantId/hosts/:hostIp/securityGroups/:securityGroupId/securityGroupRules/:securityGroupRuleId` | `SecurityGroupController` | Xóa security group rule | MECM, hạ tầng, ghi |
| R16 | POST | `/v1/tenants/:tenantId/hosts/:hostIp/images` | `VmImageController` | Tạo image | MECM, hạ tầng, ghi |
| R17 | GET | `/v1/tenants/:tenantId/hosts/:hostIp/images` | `VmImageController` | Liệt kê image | MECM, hạ tầng |
| R18 | GET | `/v1/tenants/:tenantId/hosts/:hostIp/images/:imageId` | `VmImageController` | Đọc image | MECM, hạ tầng |
| R19 | POST | `/v1/tenants/:tenantId/hosts/:hostIp/images/:imageId` | `VmImageController` | Import image | MECM, hạ tầng, ghi |
| R20 | DELETE | `/v1/tenants/:tenantId/hosts/:hostIp/images/:imageId` | `VmImageController` | Xóa image | MECM, hạ tầng, ghi |
| R21 | POST | `/v1/tenants/:tenantId/hosts/:hostIp/servers` | `VmController` | Tạo VM | MECM, hạ tầng, ghi |
| R22 | GET | `/v1/tenants/:tenantId/hosts/:hostIp/servers` | `VmController` | Liệt kê VM | MECM, hạ tầng |
| R23 | GET | `/v1/tenants/:tenantId/hosts/:hostIp/servers/:serverId` | `VmController` | Đọc VM | MECM, hạ tầng |
| R24 | POST | `/v1/tenants/:tenantId/hosts/:hostIp/servers/:serverId` | `VmController` | Thao tác VM | MECM, hạ tầng, ghi |
| R25 | DELETE | `/v1/tenants/:tenantId/hosts/:hostIp/servers/:serverId` | `VmController` | Xóa VM | MECM, hạ tầng, ghi |

## Thứ tự test đề nghị

1. Import collection/environment trong `postman/`, chạy 5 smoke request: 2 health + 3 MEP proxy. Script kiểm tra JSON `retCode=0`, không chỉ HTTP 200; LCM proxy hiện có thể ghi body lỗi upstream với status 200.
2. Sau khi chạy `user-mgmt-master/user-mgmt-local`, lấy `mecmToken` từ U02 và điền đúng role/tenant vào environment. Dùng pre-request guard của `postman/guard-mecm-token.js` cho route cần auth. Không dùng token MEP Agent.
3. Đăng ký MEC host với VIM thật, query lại host; upload CSAR/ZIP đúng schema, phân phối, instantiate, query status, terminate. Với Resource Controller, tạo/query/xóa resource theo thứ tự phụ thuộc thực tế. Các bước ghi cần payload theo model/controller và trạng thái hạ tầng của bạn.

Collection đầy đủ `postman/applcm-api.postman_collection.json` có **toàn bộ L01–L35 và R01–R25** theo ba folder; collection smoke vẫn chỉ gồm L01–L04 và R01. Xem `postman/README.md` để biết script, body mẫu, multipart và thứ tự chạy. Không chạy cả collection full bằng Runner vì có request ghi và GET đồng bộ có side effect.
