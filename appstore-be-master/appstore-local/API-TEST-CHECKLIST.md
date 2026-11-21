# AppStore BE API test checklist

Đối chiếu annotation trong source: **81 route** qua 19 controller. ID AS01–AS81 trùng Postman collection.

Trừ các URL ngoại lệ trong `AccessTokenFilter`, API dùng header `access_token` là JWT thuần từ User Management; Auth Type Postman **No Auth**. Role `APPSTORE_TENANT`, `APPSTORE_ADMIN`, `APPSTORE_GUEST` được kiểm tra bởi `@PreAuthorize`. `không @PreAuthorize` vẫn có thể cần JWT bởi filter toàn cục. Địa chỉ `{{appstoreBase}}` là `http://127.0.0.1:38099`.

| ID | Tên request | Module | Method | Endpoint | Role | Điều kiện |
|---|---|---|---|---|---|---|
| AS01 | List AppStore applications | AppController | GET | `/mec/appstore/v1/apps` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN') || hasRole('APPSTORE_GUEST')` | DB/JWT |
| AS02 | Create AppStore application | AppController | POST | `/mec/appstore/v1/apps` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS03 | Merge uploaded application chunks | AppController | GET | `/mec/appstore/v1/apps/merge` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS04 | Upload application archive chunk | AppController | POST | `/mec/appstore/v1/apps/upload` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | Cần file/kho package phù hợp |
| AS05 | Register VM application | AppController | POST | `/mec/appstore/v1/apps/vm-register` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS06 | Delete AppStore application | AppController | DELETE | `/mec/appstore/v1/apps/{{appId}}` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS07 | Get AppStore application details | AppController | GET | `/mec/appstore/v1/apps/{{appId}}` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN') || hasRole('APPSTORE_GUEST')` | DB/JWT |
| AS08 | Download application icon | AppController | GET | `/mec/appstore/v1/apps/{{appId}}/icon` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN') || hasRole('APPSTORE_GUEST')` | Cần file/kho package phù hợp |
| AS09 | List packages of application | AppController | GET | `/mec/appstore/v1/apps/{{appId}}/packages` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN') || hasRole('APPSTORE_GUEST')` | DB/JWT |
| AS10 | List connected AppStores | AppStoreController | GET | `/mec/appstore/v1/appstores` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS11 | Register connected AppStore | AppStoreController | POST | `/mec/appstore/v1/appstores` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS12 | Delete connected AppStore | AppStoreController | DELETE | `/mec/appstore/v1/appstores/{{appStoreId}}` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS13 | Get connected AppStore details | AppStoreController | GET | `/mec/appstore/v1/appstores/{{appStoreId}}` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS14 | Update connected AppStore | AppStoreController | PUT | `/mec/appstore/v1/appstores/{{appStoreId}}` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS15 | Search connected AppStores with pagination | AppStoreV2Controller | GET | `/mec/appstore/v2/appstores` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS16 | Check package conversion tool | AppToolCheckController | GET | `/mec/appstore/v1/tool/check` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN') || hasRole('APPSTORE_GUEST')` | DB/JWT |
| AS17 | Create application via v2 API | AppV2Controller | POST | `/mec/appstore/v2/apps` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS18 | Query applications via v2 API | AppV2Controller | POST | `/mec/appstore/v2/apps/action/query` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN') || hasRole('APPSTORE_GUEST')` | DB/JWT |
| AS19 | Set featured applications | AppV2Controller | PUT | `/mec/appstore/v2/apps/hotapps` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS20 | Get application details via v2 API | AppV2Controller | GET | `/mec/appstore/v2/apps/{{appId}}` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN') || hasRole('APPSTORE_GUEST')` | DB/JWT |
| AS21 | List application packages via v2 API | AppV2Controller | GET | `/mec/appstore/v2/apps/{{appId}}/packages` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN') || hasRole('APPSTORE_GUEST')` | DB/JWT |
| AS22 | List application comments | CommentController | GET | `/mec/appstore/v1/apps/{{appId}}/comments` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_GUEST') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS23 | Add application comment | CommentController | POST | `/mec/appstore/v1/apps/{{appId}}/comments` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS24 | List application comments with pagination | CommentV2Controller | GET | `/mec/appstore/v2/apps/{{appId}}/comments` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_GUEST') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS25 | Check AppStore BE health | HealthCheck | GET | `/health` | `không @PreAuthorize` | Local health, không token |
| AS26 | List MEC hosts for application package | MecmWrapperController | GET | `/mec/appstore/v1/mechosts` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | Cần tích hợp ATP/MECM/kho package tùy route |
| AS27 | List AppStore messages | MessageController | GET | `/mec/appstore/v1/messages` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS28 | Create AppStore message | MessageController | POST | `/mec/appstore/v1/messages` | `không @PreAuthorize` | Public callback, xem body contract |
| AS29 | Delete AppStore message | MessageController | DELETE | `/mec/appstore/v1/messages/{{messageId}}` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS30 | Get AppStore message details | MessageController | GET | `/mec/appstore/v1/messages/{{messageId}}` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS31 | Download AppStore message attachment | MessageController | GET | `/mec/appstore/v1/messages/{{messageId}}/action/download` | `hasRole('APPSTORE_ADMIN')` | Cần file/kho package phù hợp |
| AS32 | Mark AppStore message as read | MessageController | PUT | `/mec/appstore/v1/messages/{{messageId}}/action/readed` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS33 | Create AppStore message via v2 API | MessageV2Controller | POST | `/mec/appstore/v2/messages` | `không @PreAuthorize` | DB/JWT |
| AS34 | Query AppStore messages via v2 API | MessageV2Controller | POST | `/mec/appstore/v2/messages/action/query` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS35 | Create application order | OrderController | POST | `/mec/appstore/v1/orders` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS36 | List application orders | OrderController | POST | `/mec/appstore/v1/orders/list` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS37 | Activate application order | OrderController | POST | `/mec/appstore/v1/orders/{{orderId}}/activation` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS38 | Deactivate application order | OrderController | POST | `/mec/appstore/v1/orders/{{orderId}}/deactivation` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS39 | Update application package | PackageController | PUT | `/mec/appstore/v1/apps/{{appId}}/package/{{packageId}}` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS40 | Delete application package | PackageController | DELETE | `/mec/appstore/v1/apps/{{appId}}/packages/{{packageId}}` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS41 | Get application package details | PackageController | GET | `/mec/appstore/v1/apps/{{appId}}/packages/{{packageId}}` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS42 | Download application package | PackageController | GET | `/mec/appstore/v1/apps/{{appId}}/packages/{{packageId}}/action/download` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | Cần file/kho package phù hợp |
| AS43 | Publish application package | PackageController | POST | `/mec/appstore/v1/apps/{{appId}}/packages/{{packageId}}/action/publish` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | Cần tích hợp ATP/MECM/kho package tùy route |
| AS44 | Submit application package for testing | PackageController | POST | `/mec/appstore/v1/apps/{{appId}}/packages/{{packageId}}/action/test` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | Cần tích hợp ATP/MECM/kho package tùy route |
| AS45 | Unpublish application package | PackageController | POST | `/mec/appstore/v1/apps/{{appId}}/packages/{{packageId}}/action/unpublish` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS46 | Upload application package file | PackageController | POST | `/mec/appstore/v1/apps/{{appId}}/packages/{{packageId}}/files` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | Cần file/kho package phù hợp |
| AS47 | Download application package icon | PackageController | GET | `/mec/appstore/v1/apps/{{appId}}/packages/{{packageId}}/icon` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN') || hasRole('APPSTORE_GUEST')` | Cần file/kho package phù hợp |
| AS48 | Sync application package with MEAO | PackageController | GET | `/mec/appstore/v1/apps/{{appId}}/packages/{{packageId}}/meao/{{meaoId}}/action/sync` | `hasRole('APPSTORE_ADMIN')` | Cần tích hợp ATP/MECM/kho package tùy route |
| AS49 | List application packages | PackageController | GET | `/mec/appstore/v1/packages` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS50 | Get package details via v2 API | PackageV2Controller | GET | `/mec/appstore/v2/apps/{{appId}}/packages/{{packageId}}` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS51 | Publish package via v2 API | PackageV2Controller | POST | `/mec/appstore/v2/apps/{{appId}}/packages/{{packageId}}/action/publish` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | Cần tích hợp ATP/MECM/kho package tùy route |
| AS52 | List packages with time filters | PackageV2Controller | GET | `/mec/appstore/v2/packages` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN') || hasRole('APPSTORE_GUEST')` | DB/JWT |
| AS53 | Query packages via v2 API | PackageV2Controller | POST | `/mec/appstore/v2/packages/action/query` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS54 | List pullable packages with pagination | PackageV2Controller | GET | `/mec/appstore/v2/packages/pullable` | `không @PreAuthorize` | DB/JWT |
| AS55 | List pushable packages with pagination | PackageV2Controller | GET | `/mec/appstore/v2/packages/pushable` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS56 | List pullable packages from platform | PackageV2Controller | GET | `/mec/appstore/v2/packages/{{platformId}}/pullable` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS57 | Create upload progress record | ProgressController | POST | `/mec/appstore/v1/upload_progress` | `không @PreAuthorize` | Cần file/kho package phù hợp |
| AS58 | Update upload progress record | ProgressController | PUT | `/mec/appstore/v1/upload_progress` | `không @PreAuthorize` | Cần file/kho package phù hợp |
| AS59 | Get upload progress by package | ProgressController | GET | `/mec/appstore/v1/upload_progress/package/{{packageId}}` | `không @PreAuthorize` | Cần file/kho package phù hợp |
| AS60 | Get upload progress by package and MEAO | ProgressController | GET | `/mec/appstore/v1/upload_progress/package/{{packageId}}/meao/{{meaoId}}` | `không @PreAuthorize` | Cần file/kho package phù hợp |
| AS61 | Delete upload progress record | ProgressController | DELETE | `/mec/appstore/v1/upload_progress/{{progressId}}` | `không @PreAuthorize` | Cần file/kho package phù hợp |
| AS62 | Get upload progress record | ProgressController | GET | `/mec/appstore/v1/upload_progress/{{progressId}}` | `không @PreAuthorize` | Cần file/kho package phù hợp |
| AS63 | Clean application experience environment | ProjectController | POST | `/mec/appstore/v1/experience/clean` | `hasRole('DEVELOPER_TENANT') || hasRole('DEVELOPER_ADMIN')` | Cần tích hợp ATP/MECM/kho package tùy route |
| AS64 | Get experience container status | ProjectController | GET | `/mec/appstore/v1/experience/container/workStatus` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN') || hasRole('APPSTORE_GUEST')` | Cần tích hợp ATP/MECM/kho package tùy route |
| AS65 | Deploy application experience | ProjectController | POST | `/mec/appstore/v1/experience/deploy` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN') || hasRole('APPSTORE_GUEST')` | Cần tích hợp ATP/MECM/kho package tùy route |
| AS66 | Get experience package status | ProjectController | GET | `/mec/appstore/v1/experience/packages/{{packageId}}/status` | `hasRole('APPSTORE_TENANT') || hasRole('APPSTORE_ADMIN') || hasRole('APPSTORE_GUEST')` | Cần tích hợp ATP/MECM/kho package tùy route |
| AS67 | List pullable packages | PushablePackageController | GET | `/mec/appstore/v1/packages/pullable` | `không @PreAuthorize` | DB/JWT |
| AS68 | List pushable packages | PushablePackageController | GET | `/mec/appstore/v1/packages/pushable` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS69 | Download package icon | PushablePackageController | GET | `/mec/appstore/v1/packages/{{packageId}}/action/download-icon` | `không @PreAuthorize` | Cần file/kho package phù hợp |
| AS70 | Download package for target AppStore | PushablePackageController | GET | `/mec/appstore/v1/packages/{{packageId}}/action/download-package` | `không @PreAuthorize` | Cần file/kho package phù hợp |
| AS71 | Pull package from remote AppStore | PushablePackageController | POST | `/mec/appstore/v1/packages/{{packageId}}/action/pull` | `hasRole('APPSTORE_ADMIN')` | Cần tích hợp ATP/MECM/kho package tùy route |
| AS72 | Push package to remote AppStore | PushablePackageController | POST | `/mec/appstore/v1/packages/{{packageId}}/action/push` | `hasRole('APPSTORE_ADMIN')` | Cần tích hợp ATP/MECM/kho package tùy route |
| AS73 | Check if package is pushable | PushablePackageController | GET | `/mec/appstore/v1/packages/{{packageId}}/pushable` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS74 | List pullable packages from platform | PushablePackageController | GET | `/mec/appstore/v1/packages/{{platformId}}/pullable` | `hasRole('APPSTORE_ADMIN')` | DB/JWT |
| AS75 | Upload host configuration file | SystemController | POST | `/mec/appstore/v1/system/host/files` | `hasRole('DEVELOPER_TENANT') || hasRole('DEVELOPER_ADMIN')` | Cần file/kho package phù hợp |
| AS76 | Search system hosts | SystemController | GET | `/mec/appstore/v1/system/hosts` | `hasRole('DEVELOPER_ADMIN')` | DB/JWT |
| AS77 | Register system host | SystemController | POST | `/mec/appstore/v1/system/hosts` | `hasRole('DEVELOPER_ADMIN')` | DB/JWT |
| AS78 | Delete system host | SystemController | DELETE | `/mec/appstore/v1/system/hosts/{{hostId}}` | `hasRole('DEVELOPER_ADMIN')` | DB/JWT |
| AS79 | Get system host details | SystemController | GET | `/mec/appstore/v1/system/hosts/{{hostId}}` | `hasRole('DEVELOPER_ADMIN')` | DB/JWT |
| AS80 | Update system host | SystemController | PUT | `/mec/appstore/v1/system/hosts/{{hostId}}` | `hasRole('DEVELOPER_ADMIN')` | DB/JWT |
| AS81 | Get third-party system by type | ThirdSystemController | GET | `/mec/appstore/v1/thirdsystem/systemType/{{type}}` | `không @PreAuthorize` | DB/JWT |
