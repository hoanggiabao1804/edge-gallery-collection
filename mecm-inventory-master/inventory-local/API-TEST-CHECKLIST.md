# Inventory + MECM North: API test checklist

Đối chiếu từ annotation trong source: **41 Inventory + 8 North = 49 route**. ID trùng collection Postman.

Tất cả request trừ `/health` cần header `access_token: {{mecmToken}}` do pre-request script cấp request thêm vào. `MECM_ADMIN`/`MECM_TENANT`/`MECM_GUEST` hoặc `APPSTORE_*` theo cột role. Không dùng Bearer Auth của Postman. `public` ở cột role chỉ là không có `@PreAuthorize`; filter JWT toàn cục vẫn có thể yêu cầu token (ví dụ N08).

| ID | Tên request | Module | Method | Endpoint | Vai trò | Điều kiện |
|---|---|---|---|---|---|---|
| I01 | Delete all application repositories | AppRepoInventoryHandler | DELETE | `/inventory/v1/apprepos` | `hasRole('MECM_ADMIN')` | DB / token |
| I02 | List application repositories | AppRepoInventoryHandler | GET | `/inventory/v1/apprepos` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | DB / token |
| I03 | Register application repository | AppRepoInventoryHandler | POST | `/inventory/v1/apprepos` | `hasRole('MECM_ADMIN')` | DB / token |
| I04 | Delete application repository by endpoint | AppRepoInventoryHandler | DELETE | `/inventory/v1/apprepos/{{repoEndpoint}}` | `hasRole('MECM_ADMIN')` | DB / token |
| I05 | Get application repository by endpoint | AppRepoInventoryHandler | GET | `/inventory/v1/apprepos/{{repoEndpoint}}` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | DB / token |
| I06 | Update application repository by endpoint | AppRepoInventoryHandler | PUT | `/inventory/v1/apprepos/{{repoEndpoint}}` | `hasRole('MECM_ADMIN')` | DB / token |
| I07 | List AppStores without credentials | AppStoreInventoryHandler | GET | `/inventory/v1/appstore` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | DB / token |
| I08 | Get AppStore without credentials by IP | AppStoreInventoryHandler | GET | `/inventory/v1/appstore/{{appstoreIp}}` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | DB / token |
| I09 | Delete all AppStore records | AppStoreInventoryHandler | DELETE | `/inventory/v1/appstores` | `hasRole('MECM_ADMIN')` | DB / token |
| I10 | List AppStore records | AppStoreInventoryHandler | GET | `/inventory/v1/appstores` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | DB / token |
| I11 | Register AppStore record | AppStoreInventoryHandler | POST | `/inventory/v1/appstores` | `hasRole('MECM_ADMIN')` | DB / token |
| I12 | Delete AppStore record by IP | AppStoreInventoryHandler | DELETE | `/inventory/v1/appstores/{{appstoreIp}}` | `hasRole('MECM_ADMIN')` | DB / token |
| I13 | Get AppStore record by IP | AppStoreInventoryHandler | GET | `/inventory/v1/appstores/{{appstoreIp}}` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | DB / token |
| I14 | Update AppStore record by IP | AppStoreInventoryHandler | PUT | `/inventory/v1/appstores/{{appstoreIp}}` | `hasRole('MECM_ADMIN')` | DB / token |
| I15 | Delete AppD rule configuration | AppdRuleInventoryHandler | DELETE | `/inventory/v1/tenants/{{tenantId}}/app_instances/{{appInstanceId}}/appd_configuration` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | DB / token |
| I16 | Get AppD rule configuration | AppdRuleInventoryHandler | GET | `/inventory/v1/tenants/{{tenantId}}/app_instances/{{appInstanceId}}/appd_configuration` | `hasRole('MECM_TENANT') || hasRole('MECM_GUEST') || hasRole('MECM_ADMIN')` | DB / token |
| I17 | Create AppD rule configuration | AppdRuleInventoryHandler | POST | `/inventory/v1/tenants/{{tenantId}}/app_instances/{{appInstanceId}}/appd_configuration` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | DB / token |
| I18 | Update AppD rule configuration | AppdRuleInventoryHandler | PUT | `/inventory/v1/tenants/{{tenantId}}/app_instances/{{appInstanceId}}/appd_configuration` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | DB / token |
| I19 | Check Inventory health | InventoryHandler | GET | `/inventory/v1/health` | `public` | DB / token |
| I20 | Delete all MEC hosts for tenant | MecHostInventoryHandler | DELETE | `/inventory/v1/tenants/{{tenantId}}/mechosts` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | AppLCM + AppRuleMgr qua mepm-proxy |
| I21 | List MEC hosts for tenant | MecHostInventoryHandler | GET | `/inventory/v1/tenants/{{tenantId}}/mechosts` | `public` | DB / token |
| I22 | Register MEC host for tenant | MecHostInventoryHandler | POST | `/inventory/v1/tenants/{{tenantId}}/mechosts` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | AppLCM + AppRuleMgr qua mepm-proxy |
| I23 | Delete MEC host by IP | MecHostInventoryHandler | DELETE | `/inventory/v1/tenants/{{tenantId}}/mechosts/{{hostIp}}` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | AppLCM + AppRuleMgr qua mepm-proxy |
| I24 | Get MEC host by IP | MecHostInventoryHandler | GET | `/inventory/v1/tenants/{{tenantId}}/mechosts/{{hostIp}}` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | DB / token |
| I25 | Update MEC host by IP | MecHostInventoryHandler | PUT | `/inventory/v1/tenants/{{tenantId}}/mechosts/{{hostIp}}` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | AppLCM + AppRuleMgr qua mepm-proxy |
| I26 | Add application record to MEC host | MecHostInventoryHandler | POST | `/inventory/v1/tenants/{{tenantId}}/mechosts/{{hostIp}}/apps` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | AppLCM + AppRuleMgr qua mepm-proxy |
| I27 | Remove application record from MEC host | MecHostInventoryHandler | DELETE | `/inventory/v1/tenants/{{tenantId}}/mechosts/{{hostIp}}/apps/{{appId}}` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | AppLCM + AppRuleMgr qua mepm-proxy |
| I28 | Get application record on MEC host | MecHostInventoryHandler | GET | `/inventory/v1/tenants/{{tenantId}}/mechosts/{{hostIp}}/apps/{{appId}}` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | DB / token |
| I29 | Update application record on MEC host | MecHostInventoryHandler | PUT | `/inventory/v1/tenants/{{tenantId}}/mechosts/{{hostIp}}/apps/{{appId}}` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | AppLCM + AppRuleMgr qua mepm-proxy |
| I30 | List MEC host capabilities | MecHostInventoryHandler | GET | `/inventory/v1/tenants/{{tenantId}}/mechosts/{{hostIp}}/capabilities` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | DB / token |
| I31 | List applications using host capability | MecHostInventoryHandler | GET | `/inventory/v1/tenants/{{tenantId}}/mechosts/{{hostIp}}/capabilities/{{capabilityType}}/applications` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | DB / token |
| I32 | Delete MEC host Kubernetes config | MecHostInventoryHandler | DELETE | `/inventory/v1/tenants/{{tenantId}}/mechosts/{{hostIp}}/k8sconfig` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | AppLCM + AppRuleMgr qua mepm-proxy |
| I33 | Upload MEC host Kubernetes config | MecHostInventoryHandler | POST | `/inventory/v1/tenants/{{tenantId}}/mechosts/{{hostIp}}/k8sconfig` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | AppLCM + AppRuleMgr qua mepm-proxy |
| I34 | Delete all MEPM records | MepmInventoryHandler | DELETE | `/inventory/v1/mepms` | `hasRole('MECM_ADMIN')` | DB / token |
| I35 | List MEPM records | MepmInventoryHandler | GET | `/inventory/v1/mepms` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | DB / token |
| I36 | Register MEPM record | MepmInventoryHandler | POST | `/inventory/v1/mepms` | `hasRole('MECM_ADMIN')` | DB / token |
| I37 | Delete MEPM record by IP | MepmInventoryHandler | DELETE | `/inventory/v1/mepms/{{mepmIp}}` | `hasRole('MECM_ADMIN')` | DB / token |
| I38 | Get MEPM record by IP | MepmInventoryHandler | GET | `/inventory/v1/mepms/{{mepmIp}}` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN') || hasRole('MECM_GUEST')` | DB / token |
| I39 | Update MEPM record by IP | MepmInventoryHandler | PUT | `/inventory/v1/mepms/{{mepmIp}}` | `hasRole('MECM_ADMIN')` | DB / token |
| I40 | Sync MEC host records from MEPM | MepmSyncHandler | GET | `/inventory/v1/mepms/{{mepmIp}}/mechost/sync` | `hasRole('MECM_ADMIN')` | AppLCM + AppRuleMgr qua mepm-proxy |
| I41 | Sync AppD rule records from MEPM | MepmSyncHandler | GET | `/inventory/v1/tenants/{{tenantId}}/mepms/{{mepmIp}}/apprule/sync` | `hasRole('MECM_TENANT') || hasRole('MECM_ADMIN')` | AppLCM + AppRuleMgr qua mepm-proxy |
| N01 | Check MECM North health | HealthCheckController | GET | `/north/v1/health` | `public` | DB / token |
| N02 | List MEC hosts through North API | MecHostController | GET | `/north/v1/mechosts` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB / token |
| N03 | Check health of all MEC hosts | MecHostController | GET | `/north/v1/mechosts/checkall` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB / token |
| N04 | Check MEC host health by IP | MecHostController | GET | `/north/v1/mechosts/{{hostIp}}/health` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB / token |
| N05 | Upload package through North API | MecmPackageController | POST | `/north/v1/tenants/{{tenantId}}/package` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | APM/AppO/AppStore chưa triển khai |
| N06 | Delete package through North API | MecmPackageController | DELETE | `/north/v1/tenants/{{tenantId}}/packages/{{mecmPackageId}}` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | APM/AppO/AppStore chưa triển khai |
| N07 | Get package through North API | MecmPackageController | GET | `/north/v1/tenants/{{tenantId}}/packages/{{mecmPackageId}}` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | APM/AppO/AppStore chưa triển khai |
| N08 | List system images through North API | SysImageController | GET | `/north/v1/system/images` | `public` | APM/AppO/AppStore chưa triển khai |
