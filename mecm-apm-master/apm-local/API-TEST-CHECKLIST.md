# MECM APM API test checklist

18 route được đối chiếu từ `ApmHandler` (17) và `ApmSyncHandler` (1). ID AP01–AP18 trùng collection.

Tất cả trừ health cần `access_token: {{mecmToken}}`; Auth Type của Postman là **No Auth**. `tenantId` là userId tương ứng JWT.

| ID | Tên request | Module | Method | Endpoint | Role | Ghi chú |
|---|---|---|---|---|---|---|
| AP01 | Upload application package CSAR | ApmHandler | POST | `/apm/v1/tenants/{{tenantId}}/packages/upload` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | Chọn CSAR; tạo bản ghi/async distribute |
| AP02 | Find MEC hosts matching deployment intent | ApmHandler | POST | `/apm/v1/tenants/{{tenantId}}/intent` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | Đọc/ghi DB và có thể gọi Inventory/MEPM |
| AP03 | Onboard package from AppStore | ApmHandler | POST | `/apm/v1/tenants/{{tenantId}}/packages` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | Đọc/ghi DB và có thể gọi Inventory/MEPM |
| AP04 | Get application package details | ApmHandler | GET | `/apm/v1/tenants/{{tenantId}}/packages/{{appPackageId}}` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | Đọc/ghi DB và có thể gọi Inventory/MEPM |
| AP05 | Get application template from package | ApmHandler | GET | `/apm/v1/tenants/{{tenantId}}/packages/{{appPackageId}}/apptemplate` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | Đọc/ghi DB và có thể gọi Inventory/MEPM |
| AP06 | Delete application package | ApmHandler | DELETE | `/apm/v1/tenants/{{tenantId}}/packages/{{appPackageId}}` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | Đọc/ghi DB và có thể gọi Inventory/MEPM |
| AP07 | Download application package | ApmHandler | GET | `/apm/v1/tenants/{{tenantId}}/packages/{{appPackageId}}/download` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | Đọc/ghi DB và có thể gọi Inventory/MEPM |
| AP08 | List tenant application packages | ApmHandler | GET | `/apm/v1/tenants/{{tenantId}}/packages` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | Đọc/ghi DB và có thể gọi Inventory/MEPM |
| AP09 | Remove package from MEC host | ApmHandler | DELETE | `/apm/v1/tenants/{{tenantId}}/packages/{{appPackageId}}/hosts/{{hostIp}}` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | Đọc/ghi DB và có thể gọi Inventory/MEPM |
| AP10 | Check APM health | ApmHandler | GET | `/apm/v1/health` | `public` | Đọc/ghi DB và có thể gọi Inventory/MEPM |
| AP11 | List application info for AppStore | ApmHandler | GET | `/apm/v1/apps/info/appstores/{{appstoreIp}}` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | AppStore và Inventory cần bản ghi thực |
| AP12 | Start application synchronization | ApmHandler | POST | `/apm/v1/apps/sync` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | AppStore và Inventory cần bản ghi thực |
| AP13 | Get application synchronization status | ApmHandler | GET | `/apm/v1/apps/syncstatus` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | AppStore và Inventory cần bản ghi thực |
| AP14 | Get package synchronization status | ApmHandler | GET | `/apm/v1/apps/{{appId}}/packages/{{packageId}}/syncstatus` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | Đọc/ghi DB và có thể gọi Inventory/MEPM |
| AP15 | Query application resource requirements | ApmHandler | POST | `/apm/v1/tenants/{{tenantId}}/apps/resources` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | Đọc/ghi DB và có thể gọi Inventory/MEPM |
| AP16 | Get package resource template | ApmHandler | GET | `/apm/v1/tenants/{{tenantId}}/apps/{{appId}}/packages/{{appPackageId}}/resourceTemplate` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | Đọc/ghi DB và có thể gọi Inventory/MEPM |
| AP17 | Customize application resources | ApmHandler | POST | `/apm/v1/tenants/{{tenantId}}/customizeResource` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | Đọc/ghi DB và có thể gọi Inventory/MEPM |
| AP18 | Sync application package information | ApmSyncHandler | POST | `/apm/v1/tenants/{{tenantId}}/app_package_infos/sync` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | Đồng bộ qua MEPM/AppLCM |
