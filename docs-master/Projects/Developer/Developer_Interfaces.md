Developer Interfaces
==============
- [Developer Interfaces](#developer-interfaces)
  - [1. Plugin](#1-plugin)
    - [1.1 POST upload plugin](#11-post-upload-plugin)
    - [1.2 GET all plugin](#12-get-all-plugin)
    - [1.3 DELETE one plugin](#13-delete-one-plugin)
    - [1.4 GET download plugin](#14-get-download-plugin)
    - [1.5 GET download logo](#15-get-download-logo)
    - [1.6 GET download api](#16-get-download-api)
    - [1.7 PUT update plugin](#17-put-update-plugin)
    - [1.8 PUT mark plugin](#18-put-mark-plugin)
    - [1.9 GET api content](#19-get-api-content)
  - [2. Container Image](#2-container-image)
    - [2.1 POST upload container image](#21-post-upload-container-image)
    - [2.2 Cancel upload container image](#22-delete-upload-container-image)
    - [2.3 PUT modify image](#23-put-modify-image)
    - [2.4 DELETE container image](#24-delete-container-image)
    - [2.5 GET download image](#25-get-download-image)
    - [2.6 POST query all image](#26-post-query-all-image)
    - [2.7 GET merge container image](#27-get-merge-container-image)
    - [2.8 GET synchronize image](#28-get-synchronize-image)
  - [3. Application](#3-application)
    - [3.1 GET one page application](#31-get-one-page-application)
    - [3.2 GET one application](#32-get-one-application)
    - [3.3 POST create one application](#33-post-create-one-application)
    - [3.4 DELETE one application](#34-delete-one-application)
    - [3.5 PUT modify one application](#35-put-modify-one-application)
    - [3.6 GET application detail](#36-get-application-detail)
    - [3.7 PUT modify application detail](#37-put-modify-application-detail)
  - [4. Mep-hosts](#4-mep-hosts)
    - [4.1 GET all host](#41-get-all-host)
    - [4.2 GET one host](#42-get-one-host)
    - [4.3 POST create one host](#43-post-create-one-host)
    - [4.4 DELETE one host](#44-delete-one-host)
    - [4.5 PUT modify one host](#45-put-modify-one-host)
    - [4.6 GET host logs](#46-get-host-logs)
	- [4.7 POST upload config file](#47-post-upload-config-file)
  - [5. Capability-groups](#5-capability-groups)
    - [5.1 POST create group](#51-post-create-group)
    - [5.2 GET all group](#52-get-all-group)
    - [5.3 GET one group](#53-get-one-group)
    - [5.4 DELETE one group](#54-delete-one-group)
  - [6. Upload-files](#6-upload-files)
    - [6.1 GET one file](#61-get-one-file)
    - [6.2 POST upload one file](#62-post-upload-one-file)
    - [6.3 POST get sample code](#63-post-get-sample-code)
    - [6.4 GET file stream](#64-get-file-stream)
    - [6.5 GET sdk code](#65-get-sdk-code)
    - [6.6 POST sample content](#66-post-sample-content)
    - [6.7 POST sample structure](#67-post-sample-structure)
    - [6.8 DELETE one file](#68-delete-one-file)
  - [7. Capabilities](#7-capabilities)
    - [7.1 POST create capability](#71-post-create-capability)
    - [7.2 GET all capability](#72-get-all-capability)
    - [7.3 GET one capability](#73-get-one-capability)
    - [7.4 DELETE one capability](#74-delete-one-capability)
    - [7.5 PUT one capability](#75-put-one-capability)
  - [8. Capability-Groups Query](#8-capability-groups-query)
    - [8.1 GET group by type](#81-get-group-by-type)
  - [9. Flavors](#9-flavors)
    - [9.1 GET all flavor](#91-get-all-flavor)
    - [9.2 POST create one flavor](#92-post-create-one-flavor)
	- [9.3 GET one flavor](#93-get-one-flavor)
	- [9.4 DELETE one flavor](#94-delete-one-flavor)
  - [10. AppScript](#10-appscript)
    - [10.1 POST upload script file](#101-post-upload-script-file)
  - [11. Health](#11-health)
    - [11.1 GET health check](#111-get-health-check)
  - [12. Anti-Affinity Group](#12-anti-affinity-group)
    - [12.1 GET all anti-affinity groups](#121-get-all-anti-affinity-groups)
    - [12.2 POST create anti-affinity group](#122-post-create-anti-affinity-group)
    - [12.3 PUT anti-affinity group](#123-put-anti-affinity-group)
    - [12.4 DELETE anti-affinity group](#124-delete-anti-affinity-group)  
  - [13. VmApp](#13-vmapp)
    - [13.1 GET all vm](#131-get-all-vm)
    - [13.2 POST create vm](#132-post-create-vm)
    - [13.3 GET one vm](#133-get-one-vm)
    - [13.4 PUT modify vm](#134-put-modify-vm)
    - [13.5 DELETE one vm](#135-delete-one-vm)
  - [14. Capability-group stats](#14-capability-group-stats)
    - [14.1 GET group stats](#141-get-group-stats) 
  - [15. AppConfiguration](#15-appconfiguration) 
    - [15.1 GET app cert](#151-get-app-cert)
    - [15.2 POST create app cert](#152-post-create-app-cert)
    - [15.3 PUT app cert](#153-put-app-cert)
    - [15.4 DELETE app cert](#154-delete-app-cert)
    - [15.5 GET all dns](#155-get-all-dns)
    - [15.6 POST create dns](#156-post-create-dns)
    - [15.7 PUT modify dns](#157-put-modify-dns)
    - [15.8 DELETE dns](#158-delete-dns)
    - [15.9 GET all produced svc](#159-get-all-produced-svc)
    - [15.10 POST create produced svc](#1510-post-create-produced-svc)
    - [15.11 PUT modify produced svc](#1511-put-modify-produced-svc)
    - [15.12 DELETE produced svc](#1512-delete-produced-svc)
    - [15.13 GET all required svc](#1513-get-all-required-svc)
    - [15.14 POST create required svc](#1514-post-create-required-svc)
    - [15.15 PUT modify required svc](#1515-put-modify-required-svc)
    - [15.16 DELETE required svc](#1516-delete-required-svc)
    - [15.17 GET all traffic rule](#1517-get-all-traffic-rule)
    - [15.18 POST create traffic rule](#1518-post-create-traffic-rule)
    - [15.19 PUT modify traffic rule](#1519-put-modify-traffic-rule)
    - [15.20 DELETE traffic rule](#1520-delete-traffic-rule)
    - [15.21 GET app configuration](#1521-get-app-configuration)
    - [15.22 PUT app configuration](#1522-put-app-configuration)
  - [16. Capability-group stats query](#16-capability-group-stats-query)
    - [16.1 GET stats by type](#161-get-stats-by-type) 
  - [17. Operation](#17-operation)
    - [17.1 GET one operation](#171-get-one-operation)
  - [18. Capability query](#18-capability-query)
    - [18.1 GET capability by groupid](#181-get-capability-by-groupid) 
    - [18.2 GET capability by en name](#182-get-capability-by-en-name)  
    - [18.3 GET capability by name](#183-get-capability-by-name)
    - [18.4 GET capability by projectid](#184-get-capability-by-projectid)
    - [18.5 GET capability by type](#185-get-capability-by-type)
  - [19. Profile](#19-profile)
    - [19.1 POST create profile](#191-post-create-profile)
    - [19.2 GET download file](#192-get-download-file)
    - [19.3 PUT update profile](#193-put-update-profile)
    - [19.4 GET query all profiles](#194-get-query-all-profiles)
    - [19.5 GET query one profile](#195-get-query-one-profile)
    - [19.6 DELETE delete one profile](#196-delete-one-profile)
    - [19.7 POST create application by profile id](#197-post-create-application-by-profile-id)
  - [20. VmApp-network](#20-vmapp-network)
    - [20.1 GET all network](#201-get-all-network)
    - [20.2 POST create network](#202-post-create-network)
    - [20.3 GET one network](#203-get-one-network)
    - [20.4 PUT modify network](#204-put-modify-network)
    - [20.5 DELETE network](#205-delete-network)
  - [21. UserData](#21-userdata)
    - [21.1 GET all userdata](#211-get-all-userdata)
  - [22. Pkg-specs](#22-pkg-specs)
    - [22.1 GET all pkg specs](#221-get-all-pkg-specs)
  - [23. VmApp-operation](#23-vmapp-operation)
    - [23.1 POST export image](#231-post-export-image)
    - [23.2 GET ssh url](#232-get-ssh-url)
    - [23.3 GET vnc url](#233-get-vnc-url)
    - [23.4 POST instantiate vm](#234-post-instantiate-vm)
    - [23.5 GET merge app file](#235-get-merge-app-file)
    - [23.6 POST upload file](#236-post-upload-file)
  - [24. ContainerApp-operation](#24-containerapp-operation)
	  - [24.1 GET container ssh url](#241-get-container-ssh-url)
	  - [24.2 POST instantiate container](#242-post-instantiate-container)
  - [25. App-operation](#25-app-operation)
	  - [25.1 POST clean env](#251-post-clean-env)
	  - [25.2 GET atp tests](#252-get-atp-tests)
	  - [25.3 POST create atp tests](#253-post-create-atp-tests)
	  - [25.4 POST generate pkg](#254-post-generate-pkg)
	  - [25.5 GET one atp test](#255-get-one-atp-test)
	  - [25.6 POST release app](#256-post-release-app)
	  - [25.7 PUT select host](#257-put-select-host)
  - [26. AppPackage](#26-apppackage)
	  - [26.1 GET app package](#261-get-app-package)
	  - [26.2 POST get package content](#262-post-get-package-content)
	  - [26.3 GET package structure](#263-get-package-structure)
	  - [26.4 PUT modify package content](#264-put-modify-package-content)
	  - [26.5 POST zip package](#265-post-zip-package)
  - [27. Helmcharts](#27-helmcharts)
  	- [27.1 GET helm chart](#271-get-helm-chart)
    - [27.2 DELETE helm chart](#272-delete-helm-chart)
    - [27.3 POST download helmchart](#273-post-download-helmchart)
    - [27.4 GET helmchart content](#274-get-helmchart-content)
    - [27.5 GET all helmchart](#275-get-all-helmchart)
    - [27.6 POST upload helmchart](#276-post-zip-package)
    - [27.7 PUT modify helm content](#277-put-modify-helm-content)
  - [28. ReleasedPackage](#28-releasedpackage)
	  - [28.1 GET all released pkg](#281-get-all-released-pkg)
	  - [28.2 DELETE released pkg](#282-delete-released-pkg)
	  - [28.3 POST release pkg](#283-post-release-pkg)
	  - [28.4 POST get released content](#284-post-get-released-content)
	  - [28.5 POST synchronize pkg](#285-post-synchronize-pkg)
	  - [28.6 GET released pkg structure](#286-get-released-pkg-structure)
	  - [28.7 PUT modify pkg content](#287-put-modify-pkg-content)
  - [29. VmImage](#29-vmImage)
    - [29.1 GET check upload](#291-get-check-upload])
    - [29.2 POST upload vm image](#292-postt-upload-vm-image)
    - [29.3 DELETE cancel upload vm image](#293-delete-cancel-upload-vm-image)
    - [29.4 POST create vm image](#294-post-create-vm-image)
    - [29.5 GET one vm image](#295-get-one-vm-image)
    - [29.6 PUT modify vm image](#296-put-modify-vm-image)
    - [29.7 DELETE vm image](#297-delete-vm-image)
    - [29.8 GET download vm image](#298-get-download-vm-image)
    - [29.9 POST get all vm image](#299-post-get-all-vm-image)
    - [29.10 POST slim vm image](#2910-post-slim-vm-image)
    - [29.11 GET merge vm image](#2911-get-merge-vm-image)
    - [29.12 PUT publish image](#2912-put-publish-image)
    - [29.13 PUT reset image](#2913-put-reset-image)


## 1. Plugin
Development environment plug-in or sdk
### 1.1 POST upload plugin 
Upload one plugin with some params.
```
Resource URI: /mec/developer/v1/plugins/
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|pluginFile|pluginfile|requestpart|yes|
|logoFile|pluginlogofile|requestpart|yes|
|apiFile|pluginapifile|requestpart|yes|
|pluginName|pluginname|requestparam|yes|
|codeLanguage|languagerepresentedbytheplugin|requestparam|yes|
|pluginType|1plugin2sdk|requestparam|yes|
|version|pluginversion|requestparam|yes|
|introduction|pluginbrief|requestparam|yes|
|userId|theauthor'sidofuploadplugin|requestparam|yes|
|userName|theauthor'snameofuploadplugin|requestparam|yes|

**Example response**
```
200 OK
{
  "pluginId": "string",
  "pluginName": "string",
  "introduction": "string",
  "satisfaction": 0,
  "codeLanguage": "string",
  "pluginType": "string",
  "version": "string",
  "scoreCount": 0,
  "downloadCount": 0,
  "logoFile": {
    "originalFileName": "string",
    "storageAddress": "string",
    "fileSize": 0,
    "hashCode": "string",
    "name": "string",
    "size": 0
  },
  "pluginFile": {
    "originalFileName": "string",
    "storageAddress": "string",
    "fileSize": 0,
    "hashCode": "string",
    "name": "string",
    "size": 0
  },
  "uploadTime": "2020-12-29T01:38:05.596Z",
  "user": {
    "userId": "string",
    "userName": "string"
  },
  "apiFile": {
    "originalFileName": "string",
    "storageAddress": "string",
    "fileSize": 0,
    "hashCode": "string",
    "name": "string",
    "size": 0
  }
}
```

### 1.2 GET all plugin

Query all plugin or sdk
```
Resource URI: /mec/developer/v1/plugins/
```
|Name|Definition|Type|Required|
|-------------| -------------|------------|------------|
|pluginType|plugin type|request param|yes|
|limit|the max count of one page|request param|yes|
|offset|start index of the page|request param|yes|

**Example response**
```
200 OK
{
  "results": [
    {}
  ],
  "limit": 0,
  "offset": 0,
  "total": 0
}
```

### 1.3 DELETE one plugin
Delete one plugin by pluginId
```
Resource URI: /mec/developer/v1/plugins/{pluginId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|pluginId|plugin id|path param|yes|

**Example response**
```
200 OK
  true
```

### 1.4 GET download plugin 
Download one plugin
```
Resource URI: /mec/developer/v1/plugins/{pluginId}/action/download
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|pluginId|plugin id|path param|yes|

**Example response**
```
200 OK
  binary output.
```

### 1.5 GET download logo
Download plugin's logo file
```
Resource URI: /mec/developer/v1/plugins/{pluginId}/action/get-logofile
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|pluginId|plugin id|path param|yes|

**Example response**
```
200 OK
  binary output.
```

### 1.6 GET download api
Download plugin's api file
```
Resource URI: /mec/developer/v1/plugins/{pluginId}/action/get-apifile
```
|Name| Definition|Type|Required|
|-------------|-------------|------------|------------|
|pluginId|plugin id|path param|yes|

**Example response**
```
200 OK
  binary output.
```

### 1.7 PUT update plugin
Update api by id
```
Resource URI: /mec/developer/v1/plugins/{pluginId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|pluginId|pluginid|pathparam|yes|
|pluginFile|pluginfile|requestpart|no|
|logoFile|pluginlogofile|requestpart|no|
|apiFile|pluginapifile|requestpart|no|
|pluginName|pluginname|requestpart|no|
|codeLanguage|languagerepresentedbytheplugin|requestpart|no|
|pluginType|1plugin2sdk|requestpart|no|
|version|pluginversion|requestpart|no|
|introduction|pluginbrief|requestpart|no|

**Example response**
```
200 OK
 {
  "pluginId": "string",
  "pluginName": "string",
  "introduction": "string",
  "satisfaction": 0,
  "codeLanguage": "string",
  "pluginType": "string",
  "version": "string",
  "scoreCount": 0,
  "downloadCount": 0,
  "logoFile": {
    "originalFileName": "string",
    "storageAddress": "string",
    "fileSize": 0,
    "hashCode": "string",
    "name": "string",
    "size": 0
  },
  "pluginFile": {
    "originalFileName": "string",
    "storageAddress": "string",
    "fileSize": 0,
    "hashCode": "string",
    "name": "string",
    "size": 0
  },
  "uploadTime": "2020-12-29T01:38:05.596Z",
  "user": {
    "userId": "string",
    "userName": "string"
  },
  "apiFile": {
    "originalFileName": "string",
    "storageAddress": "string",
    "fileSize": 0,
    "hashCode": "string",
    "name": "string",
    "size": 0
  }
}
```

### 1.8 PUT mark plugin
Update plugin satisfaction by pluginId
```
Resource URI: /mec/developer/v1/plugins/{pluginId}/action/score
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|pluginId|pluginid|pathparam|yes|
|score|pluginsatisfaction|requestparam|yes|
|userId|raterid|requestparam|yes|
|userName|ratername|requestparam|yes|

**Example response**
```
200 OK
 {
  "pluginId": "string",
  "pluginName": "string",
  "introduction": "string",
  "satisfaction": 0,
  "codeLanguage": "string",
  "pluginType": "string",
  "version": "string",
  "scoreCount": 0,
  "downloadCount": 0,
  "logoFile": {
    "originalFileName": "string",
    "storageAddress": "string",
    "fileSize": 0,
    "hashCode": "string",
    "name": "string",
    "size": 0
  },
  "pluginFile": {
    "originalFileName": "string",
    "storageAddress": "string",
    "fileSize": 0,
    "hashCode": "string",
    "name": "string",
    "size": 0
  },
  "uploadTime": "2020-12-29T01:38:05.596Z",
  "user": {
    "userId": "string",
    "userName": "string"
  },
  "apiFile": {
    "originalFileName": "string",
    "storageAddress": "string",
    "fileSize": 0,
    "hashCode": "string",
    "name": "string",
    "size": 0
  }
}
```

### 1.9 GET api content
Get plugin api content by pluginId
```
Resource URI: /mec/developer/v1/plugins/{pluginId}/action/content
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|pluginId|pluginid|pathparam|yes|

**Example response**
```
200 OK
 string output.
```

## 2. Container Image
operate about container app image
### 2.1 POST upload container image 
Upload image with some params.
```
Resource URI: /mec/developer/v2/containerimages/{imageId}/action/upload
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|imageId|imageId|path param|yes|
|id|id|query param|yes|
|chunkNumber|chunkNumber|path param|yes|
|chunkSize|chunkSize|query param|yes|
|currentChunkSize|currentChunkSize|query param|yes|
|totalSize|totalSize|query param|yes|
|identifier|identifier|query param|yes|
|filename|filename|query param|yes|
|relativePath|relativePath|query param|yes|
|totalChunks|totalChunks|query param|yes|
|type|type|query param|yes|
|file|file|query param|yes|

**Example response**
```
200 OK
{
  "headers": {
    "string": [
      "string"
    ]
  },
  "body": {},
  "statusCode": "CONTINUE",
  "statusCodeValue": 0
}
```

### 2.2 Cancel upload container image 
cancel upload image
```
Resource URI: /mec/developer/v2/containerimages/{imageId}/action/upload
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|imageId|imageId|path param|yes|

**Example response**
```
200 OK
{
  "headers": {
    "string": [
      "string"
    ]
  },
  "body": {},
  "statusCode": "CONTINUE",
  "statusCodeValue": 0
}
```

### 2.3 PUT modify image
modify image record
```
Resource URI: /mec/developer/v2/containerimages/{imageId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|ContainerImage|ContainerImage|request body param|yes|
|imageId|imageId|path param|yes|

```
ContainerImage:
{
  "imageId": "string",
  "imageName": "string",
  "imageVersion": "string",
  "userId": "string",
  "userName": "string",
  "uploadTime": "2021-10-12T08:37:38.000+0000",
  "createTime": "2021-10-12T08:37:38.000+0000",
  "imageStatus": "UPLOAD_SUCCEED",
  "imageType": "string",
  "imagePath": "string",
  "fileName": "string"
}
```
**Example response**
```
200 OK
{
  "imageId": "string",
  "imageName": "string",
  "imageVersion": "string",
  "userId": "string",
  "userName": "string",
  "uploadTime": "2021-10-12T08:37:38.000+0000",
  "createTime": "2021-10-12T08:37:38.000+0000",
  "imageStatus": "UPLOAD_SUCCEED",
  "imageType": "string",
  "imagePath": "string",
  "fileName": "string"
}
```

### 2.4 DELETE container image
delete image
```
Resource URI: /mec/developer/v2/containerimages/{imageId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|imageId|imageId|path param|yes|

**Example response**
```
200 OK
true
```

### 2.5 GET download image 
download container image 
```
Resource URI: /mec/developer/v2/containerimages/{imageId}/action/download
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|imageId|imageId|path param|yes|

**Example response**
```
200 OK
binary output.
```

### 2.6 POST query all image 
query all container image 
```
Resource URI: /mec/developer/v2/containerimages/action/get-all-images
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|ContainerImageReq|ContainerImageReq|request body param|yes|

```
ContainerImageReq:
{
  "imageName": "string",
  "userId": "string",
  "uploadTimeBegin": "string",
  "uploadTimeEnd": "string",
  "limit": 0,
  "offset": 0,
  "sortBy": "string",
  "sortOrder": "string"
}
```
**Example response**
```
200 OK
{
  "imageId": "string",
  "imageName": "string",
  "imageVersion": "string",
  "userId": "string",
  "userName": "string",
  "uploadTime": "2021-10-12T08:17:01.000Z",
  "createTime": "2021-10-12T08:17:01.000Z",
  "imageStatus": "UPLOAD_WAIT",
  "imageType": "string",
  "imagePath": "string",
  "fileName": "string"
}
```

### 2.7 GET merge container image 
merge container image 
```
Resource URI: /mec/developer/v2/containerimages/{imageId}/action/merge
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|imageId|imageId|path param|yes|
|fileName|fileName|query param|yes|
|guid|guid|query param|yes|

**Example response**
```
200 OK
{
  "headers": {
    "string": [
      "string"
    ]
  },
  "body": {},
  "statusCode": "CONTINUE",
  "statusCodeValue": 0
}
```

### 2.8 GET synchronize image 
synchronize container image 
```
Resource URI: /mec/developer/v2/containerimages/action/synchronize
```

**Example response**
```
200 OK
{
  "headers": {
    "string": [
      "string"
    ]
  },
  "body": {},
  "statusCode": "CONTINUE",
  "statusCodeValue": 0
}
```

## 3. Application
Edge application created by the developer platform
### 3.1 GET one page application
Query one page application with userId.
```
Resource URI: /mec/developer/v2/applications/
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|name|application name|query param|yes|
|limit|limit|query param|yes|
|offset|offset|query param|yes|

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "description": "string",
    "version": "string",
    "provider": "string",
    "architecture": "string",
    "appClass": "CONTAINER",
    "type": "string",
    "industry": "string",
    "iconFileId": "string",
    "guideFileId": "string",
    "appCreateType": "INTEGRATED",
    "createTime": "string",
    "status": "CREATED",
    "userId": "string",
    "userName": "string",
    "mepHostId": "string",
    "pkgSpecId": "string",
    "appPackage": {
      "id": "string",
      "appId": "string",
      "packageFileName": "string",
      "packageFilePath": "string"
    },
    "atpTestTaskList": [],
    "appConfiguration": {
      "appCertificate": {
        "ak": "string",
        "sk": "string"
      },
      "appServiceProducedList": [],
      "appServiceRequiredList": [],
      "trafficRuleList": [],
      "dnsRuleList": []
    },
    "scriptList": []
  }
]
```

### 3.2 GET one application 
Query application by id
```
Resource URI:  /mec/developer/v2/applications/{applictaionId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "description": "string",
  "version": "string",
  "provider": "string",
  "architecture": "string",
  "appClass": "CONTAINER",
  "type": "string",
  "industry": "string",
  "iconFileId": "string",
  "guideFileId": "string",
  "appCreateType": "INTEGRATED",
  "createTime": "string",
  "status": "CREATED",
  "userId": "string",
  "userName": "string",
  "mepHostId": "string",
  "pkgSpecId": "string",
  "appPackage": {
    "id": "string",
    "appId": "string",
    "packageFileName": "string",
    "packageFilePath": "string"
  },
  "atpTestTaskList": [],
  "appConfiguration": {
    "appCertificate": {
      "ak": "string",
      "sk": "string"
   },
    "appServiceProducedList": [],
    "appServiceRequiredList": [],
    "trafficRuleList": [],
    "dnsRuleList": []
  },
  "scriptList": []
}
```

### 3.3 POST create one application 
Create one application with some params
```
Resource URI: /mec/developer/v2/applications
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|Application|Entityclass|body param|yes|

```
Application:
{
  "name": "string",
  "description": "string",
  "version": "string",
  "provider": "string",
  "architecture": "string",
  "appClass": "CONTAINER",
  "type": "string",
  "industry": "string",
  "iconFileId": "string",
  "guideFileId": "string",
  "appCreateType": "INTEGRATED",
  "userId": "string",
  "userName": "string",
  "pkgSpecId": "string",
  "scriptList": [
    {
      "id": "string",
      "name": "string",
      "scriptFileId": "string",
      "createTime": "2021-12-29T06:44:05.343Z"
    }
  ]
}
```
**Example response**
```
{
  "id": "string",
  "name": "string",
  "description": "string",
  "version": "string",
  "provider": "string",
  "architecture": "string",
  "appClass": "CONTAINER",
  "type": "string",
  "industry": "string",
  "iconFileId": "string",
  "guideFileId": "string",
  "appCreateType": "INTEGRATED",
  "createTime": "string",
  "status": "CREATED",
  "userId": "string",
  "userName": "string",
  "mepHostId": "string",
  "pkgSpecId": "string",
  "appPackage": {
    "id": "string",
    "appId": "string",
    "packageFileName": "string",
    "packageFilePath": "string"
  },
  "atpTestTaskList": [],
  "appConfiguration": {
    "appCertificate": {
      "ak": "string",
      "sk": "string"
   },
    "appServiceProducedList": [],
    "appServiceRequiredList": [],
    "trafficRuleList": [],
    "dnsRuleList": []
  },
  "scriptList": []
}
```

### 3.4 DELETE one application
Delete one application by id
```
Resource URI: /mec/developer/v2/applications/{applicationId}
```
| Name          | Definition |Type   | Required|
|-------------|-------------|------------|------------|
| applicationId | applicationId id|path param|yes|

**Example response**
```
200 OK
true
```

### 3.5 PUT modify one application 
Modify one application by id
```
Resource URI: /mec/developer/v2/applications/{applicationId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|application|Application|body param|yes|

```
Application
{
  "id": "string",
  "name": "string",
  "description": "string",
  "version": "string",
  "provider": "string",
  "architecture": "string",
  "appClass": "CONTAINER",
  "type": "string",
  "industry": "string",
  "iconFileId": "string",
  "guideFileId": "string",
  "appCreateType": "INTEGRATED",
  "status": "CREATED",
  "userId": "string",
  "userName": "string",
  "mepHostId": "string",
  "pkgSpecId": "string",
  "scriptList": []
}
```
**Example response**
```
200 OK
true
```

### 3.6 GET application detail
get one application detail
```
Resource URI: /mec/developer/v2/applications/{applicationId}/detail
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 OK
{
  "vmApp": {
    "id": "string",
    "name": "string",
    "description": "string",
    "version": "string",
    "provider": "string",
    "architecture": "string",
    "appClass": "CONTAINER",
    "type": "string",
    "industry": "string",
    "iconFileId": "string",
    "guideFileId": "string",
    "appCreateType": "INTEGRATED",
    "createTime": "string",
    "status": "CREATED",
    "userId": "string",
    "userName": "string",
    "mepHostId": "string",
    "pkgSpecId": "string",
    "appPackage": {
      "id": "string",
      "appId": "string",
      "packageFileName": "string",
      "packageFilePath": "string"
    },
    "atpTestTaskList": [
      {
        "id": "string",
        "appName": "string",
        "status": "string",
        "createTime": "string"
      }
    ],
    "appConfiguration": {
      "appCertificate": {
        "ak": "string",
        "sk": "string"
      },
      "appServiceProducedList": [
        {
          "appServiceProducedId": "string",
          "oneLevelName": "string",
          "oneLevelNameEn": "string",
          "twoLevelName": "string",
          "description": "string",
          "apiFileId": "string",
          "guideFileId": "string",
          "iconFileId": "string",
          "serviceName": "string",
          "internalPort": 0,
          "version": "string",
          "protocol": "string",
          "author": "string",
          "experienceUrl": "string",
          "dnsRuleIdList": [
            "string"
          ],
          "trafficRuleIdList": [
            "string"
          ]
        }
      ],
      "appServiceRequiredList": [
        {
          "id": "string",
          "oneLevelName": "string",
          "oneLevelNameEn": "string",
          "twoLevelName": "string",
          "twoLevelNameEn": "string",
          "serName": "string",
          "version": "string",
          "requestedPermissions": false,
          "appId": "string",
          "packageId": "string"
        }
      ],
      "trafficRuleList": [
        {
          "trafficRuleId": "string",
          "filterType": "string",
          "priority": 0,
          "trafficFilter": [
            {
              "srcAddress": [
                "string"
              ],
              "dstAddress": [
                "string"
              ],
              "srcPort": [
                "string"
              ],
              "dstPort": [
                "string"
              ],
              "protocol": [
                "string"
              ],
              "tag": [
                "string"
              ],
              "srcTunnelAddress": [
                "string"
              ],
              "tgtTunnelAddress": [
                "string"
              ],
              "srcTunnelPort": [
                "string"
              ],
              "dstTunnelPort": [
                "string"
              ],
              "qCI": 0,
              "dSCP": 0,
              "tC": 0
            }
          ],
          "action": "string",
          "dstInterface": [
            {
              "interfaceType": "string",
              "tunnelInfo": {
                "tunnelType": "string",
                "tunnelDstAddress": "string",
                "tunnelSrcAddress": "string",
                "tunnelSpecificData": "string"
              },
              "srcMacAddress": "string",
              "dstMacAddress": "string",
              "dstIpAddress": "string"
            }
          ]
        }
      ],
      "dnsRuleList": [
        {
          "dnsRuleId": "string",
          "domainName": "string",
          "ipAddressType": "string",
          "ipAddress": "string",
          "ttl": "string"
        }
      ]
    },
    "scriptList": [
      {
        "id": "string",
        "name": "string",
        "scriptFileId": "string",
        "createTime": "2021-12-29T07:10:56.154Z"
      }
    ],
    "vmList": [
      {
        "id": "string",
        "name": "string",
        "flavorId": "string",
        "imageId": 0,
        "targetImageId": 0,
        "vmCertificate": {
          "certificateType": "string",
          "pwdCertificate": {
            "password": "string",
            "username": "string"
          },
          "keyPairCertificate": {
            "keyPairId": "string"
          }
        },
        "userData": "string",
        "portList": [
          {
            "id": "string",
            "name": "string",
            "description": "string",
            "networkName": "string"
          }
        ],
        "status": "NOT_DEPLOY",
        "areaZone": "string",
        "flavorExtraSpecs": "string",
        "vmInstantiateInfo": {
          "operationId": "string",
          "appPackageId": "string",
          "distributedMecHost": "string",
          "mepmPackageId": "string",
          "appInstanceId": "string",
          "vmInstanceId": "string",
          "status": "PACKAGE_GENERATING",
          "instantiateTime": "2021-12-29T07:10:56.162Z",
          "log": "string",
          "vncUrl": "string",
          "portInstanceList": [
            {
              "networkName": "string",
              "ipAddress": "string"
            }
          ]
        },
        "imageExportInfo": {
          "operationId": "string",
          "imageInstanceId": "string",
          "name": "string",
          "imageFileName": "string",
          "format": "string",
          "checkSum": "string",
          "status": "IMAGE_CREATING",
          "downloadUrl": "string",
          "imageSize": "string",
          "createTime": "2021-12-29T07:10:56.162Z",
          "log": "string"
        }
      }
    ],
    "networkList": [
      {
        "id": "string",
        "name": "string",
        "description": "string"
      }
    ]
  },
  "containerApp": {
    "id": "string",
    "name": "string",
    "description": "string",
    "version": "string",
    "provider": "string",
    "architecture": "string",
    "appClass": "CONTAINER",
    "type": "string",
    "industry": "string",
    "iconFileId": "string",
    "guideFileId": "string",
    "appCreateType": "INTEGRATED",
    "createTime": "string",
    "status": "CREATED",
    "userId": "string",
    "userName": "string",
    "mepHostId": "string",
    "pkgSpecId": "string",
    "appPackage": {
      "id": "string",
      "appId": "string",
      "packageFileName": "string",
      "packageFilePath": "string"
    },
    "atpTestTaskList": [
      {
        "id": "string",
        "appName": "string",
        "status": "string",
        "createTime": "string"
      }
    ],
    "appConfiguration": {
      "appCertificate": {
        "ak": "string",
        "sk": "string"
      },
      "appServiceProducedList": [
        {
          "appServiceProducedId": "string",
          "oneLevelName": "string",
          "oneLevelNameEn": "string",
          "twoLevelName": "string",
          "description": "string",
          "apiFileId": "string",
          "guideFileId": "string",
          "iconFileId": "string",
          "serviceName": "string",
          "internalPort": 0,
          "version": "string",
          "protocol": "string",
          "author": "string",
          "experienceUrl": "string",
          "dnsRuleIdList": [
            "string"
          ],
          "trafficRuleIdList": [
            "string"
          ]
        }
      ],
      "appServiceRequiredList": [
        {
          "id": "string",
          "oneLevelName": "string",
          "oneLevelNameEn": "string",
          "twoLevelName": "string",
          "twoLevelNameEn": "string",
          "serName": "string",
          "version": "string",
          "requestedPermissions": false,
          "appId": "string",
          "packageId": "string"
        }
      ],
      "trafficRuleList": [
        {
          "trafficRuleId": "string",
          "filterType": "string",
          "priority": 0,
          "trafficFilter": [
            {
              "srcAddress": [
                "string"
              ],
              "dstAddress": [
                "string"
              ],
              "srcPort": [
                "string"
              ],
              "dstPort": [
                "string"
              ],
              "protocol": [
                "string"
              ],
              "tag": [
                "string"
              ],
              "srcTunnelAddress": [
                "string"
              ],
              "tgtTunnelAddress": [
                "string"
              ],
              "srcTunnelPort": [
                "string"
              ],
              "dstTunnelPort": [
                "string"
              ],
              "qCI": 0,
              "dSCP": 0,
              "tC": 0
            }
          ],
          "action": "string",
          "dstInterface": [
            {
              "interfaceType": "string",
              "tunnelInfo": {
                "tunnelType": "string",
                "tunnelDstAddress": "string",
                "tunnelSrcAddress": "string",
                "tunnelSpecificData": "string"
              },
              "srcMacAddress": "string",
              "dstMacAddress": "string",
              "dstIpAddress": "string"
            }
          ]
        }
      ],
      "dnsRuleList": [
        {
          "dnsRuleId": "string",
          "domainName": "string",
          "ipAddressType": "string",
          "ipAddress": "string",
          "ttl": "string"
        }
      ]
    },
    "scriptList": [
      {
        "id": "string",
        "name": "string",
        "scriptFileId": "string",
        "createTime": "2021-12-29T07:10:56.154Z"
      }
    ],
    "helmChartList": [
      {
        "id": "string",
        "name": "string",
        "helmChartFileId": "string",
        "createTime": "2021-12-29T07:10:56.162Z",
        "applicationId": "string",
        "helmChartFileList": [
          {
            "name": "string",
            "innerPath": "string",
            "children": [
              {}
            ],
            "content": "string",
            "file": false
          }
        ]
      }
    ],
    "instantiateInfo": {
      "operationId": "string",
      "appPackageId": "string",
      "distributedMecHost": "string",
      "mepmPackageId": "string",
      "appInstanceId": "string",
      "status": "PACKAGE_GENERATING",
      "log": "string",
      "instantiateTime": "2021-12-29T07:10:56.162Z",
      "pods": [
        {
          "name": "string",
          "podStatus": "string",
          "eventsInfo": "string",
          "containerList": [
            {
              "name": "string",
              "cpuUsage": "string",
              "memUsage": "string",
              "diskUsage": "string"
            }
          ]
        }
      ],
      "serviceList": [
        {
          "name": "string",
          "type": "string",
          "servicePortList": [
            {
              "port": "string",
              "targetPort": "string",
              "nodePort": "string"
            }
          ]
        }
      ]
    }
  }
}
```

### 3.7 PUT modify application detail
Update application detail
```
Resource URI: /mec/developer/v2/applications/{applicationId}/detail
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|ApplicationDetail|applicationdetail|body param|yes|

```
ApplicationDetail:
{
  "vmApp": {
    "id": "string",
    "name": "string",
    "description": "string",
    "version": "string",
    "provider": "string",
    "architecture": "string",
    "appClass": "CONTAINER",
    "type": "string",
    "industry": "string",
    "iconFileId": "string",
    "guideFileId": "string",
    "appCreateType": "INTEGRATED",
    "createTime": "string",
    "status": "CREATED",
    "userId": "string",
    "userName": "string",
    "mepHostId": "string",
    "pkgSpecId": "string",
    "appPackage": {
      "id": "string",
      "appId": "string",
      "packageFileName": "string",
      "packageFilePath": "string"
    },
    "atpTestTaskList": [
      {
        "id": "string",
        "appName": "string",
        "status": "string",
        "createTime": "string"
      }
    ],
    "appConfiguration": {
      "appCertificate": {
        "ak": "string",
        "sk": "string"
      },
      "appServiceProducedList": [
        {
          "appServiceProducedId": "string",
          "oneLevelName": "string",
          "oneLevelNameEn": "string",
          "twoLevelName": "string",
          "description": "string",
          "apiFileId": "string",
          "guideFileId": "string",
          "iconFileId": "string",
          "serviceName": "string",
          "internalPort": 0,
          "version": "string",
          "protocol": "string",
          "author": "string",
          "experienceUrl": "string",
          "dnsRuleIdList": [
            "string"
          ],
          "trafficRuleIdList": [
            "string"
          ]
        }
      ],
      "appServiceRequiredList": [
        {
          "id": "string",
          "oneLevelName": "string",
          "oneLevelNameEn": "string",
          "twoLevelName": "string",
          "twoLevelNameEn": "string",
          "serName": "string",
          "version": "string",
          "requestedPermissions": false,
          "appId": "string",
          "packageId": "string"
        }
      ],
      "trafficRuleList": [
        {
          "trafficRuleId": "string",
          "filterType": "string",
          "priority": 0,
          "trafficFilter": [
            {
              "srcAddress": [
                "string"
              ],
              "dstAddress": [
                "string"
              ],
              "srcPort": [
                "string"
              ],
              "dstPort": [
                "string"
              ],
              "protocol": [
                "string"
              ],
              "tag": [
                "string"
              ],
              "srcTunnelAddress": [
                "string"
              ],
              "tgtTunnelAddress": [
                "string"
              ],
              "srcTunnelPort": [
                "string"
              ],
              "dstTunnelPort": [
                "string"
              ],
              "qCI": 0,
              "dSCP": 0,
              "tC": 0
            }
          ],
          "action": "string",
          "dstInterface": [
            {
              "interfaceType": "string",
              "tunnelInfo": {
                "tunnelType": "string",
                "tunnelDstAddress": "string",
                "tunnelSrcAddress": "string",
                "tunnelSpecificData": "string"
              },
              "srcMacAddress": "string",
              "dstMacAddress": "string",
              "dstIpAddress": "string"
            }
          ]
        }
      ],
      "dnsRuleList": [
        {
          "dnsRuleId": "string",
          "domainName": "string",
          "ipAddressType": "string",
          "ipAddress": "string",
          "ttl": "string"
        }
      ]
    },
    "scriptList": [
      {
        "id": "string",
        "name": "string",
        "scriptFileId": "string",
        "createTime": "2021-12-29T07:10:56.154Z"
      }
    ],
    "vmList": [
      {
        "id": "string",
        "name": "string",
        "flavorId": "string",
        "imageId": 0,
        "targetImageId": 0,
        "vmCertificate": {
          "certificateType": "string",
          "pwdCertificate": {
            "password": "string",
            "username": "string"
          },
          "keyPairCertificate": {
            "keyPairId": "string"
          }
        },
        "userData": "string",
        "portList": [
          {
            "id": "string",
            "name": "string",
            "description": "string",
            "networkName": "string"
          }
        ],
        "status": "NOT_DEPLOY",
        "areaZone": "string",
        "flavorExtraSpecs": "string",
        "vmInstantiateInfo": {
          "operationId": "string",
          "appPackageId": "string",
          "distributedMecHost": "string",
          "mepmPackageId": "string",
          "appInstanceId": "string",
          "vmInstanceId": "string",
          "status": "PACKAGE_GENERATING",
          "instantiateTime": "2021-12-29T07:10:56.162Z",
          "log": "string",
          "vncUrl": "string",
          "portInstanceList": [
            {
              "networkName": "string",
              "ipAddress": "string"
            }
          ]
        },
        "imageExportInfo": {
          "operationId": "string",
          "imageInstanceId": "string",
          "name": "string",
          "imageFileName": "string",
          "format": "string",
          "checkSum": "string",
          "status": "IMAGE_CREATING",
          "downloadUrl": "string",
          "imageSize": "string",
          "createTime": "2021-12-29T07:10:56.162Z",
          "log": "string"
        }
      }
    ],
    "networkList": [
      {
        "id": "string",
        "name": "string",
        "description": "string"
      }
    ]
  },
  "containerApp": {
    "id": "string",
    "name": "string",
    "description": "string",
    "version": "string",
    "provider": "string",
    "architecture": "string",
    "appClass": "CONTAINER",
    "type": "string",
    "industry": "string",
    "iconFileId": "string",
    "guideFileId": "string",
    "appCreateType": "INTEGRATED",
    "createTime": "string",
    "status": "CREATED",
    "userId": "string",
    "userName": "string",
    "mepHostId": "string",
    "pkgSpecId": "string",
    "appPackage": {
      "id": "string",
      "appId": "string",
      "packageFileName": "string",
      "packageFilePath": "string"
    },
    "atpTestTaskList": [
      {
        "id": "string",
        "appName": "string",
        "status": "string",
        "createTime": "string"
      }
    ],
    "appConfiguration": {
      "appCertificate": {
        "ak": "string",
        "sk": "string"
      },
      "appServiceProducedList": [
        {
          "appServiceProducedId": "string",
          "oneLevelName": "string",
          "oneLevelNameEn": "string",
          "twoLevelName": "string",
          "description": "string",
          "apiFileId": "string",
          "guideFileId": "string",
          "iconFileId": "string",
          "serviceName": "string",
          "internalPort": 0,
          "version": "string",
          "protocol": "string",
          "author": "string",
          "experienceUrl": "string",
          "dnsRuleIdList": [
            "string"
          ],
          "trafficRuleIdList": [
            "string"
          ]
        }
      ],
      "appServiceRequiredList": [
        {
          "id": "string",
          "oneLevelName": "string",
          "oneLevelNameEn": "string",
          "twoLevelName": "string",
          "twoLevelNameEn": "string",
          "serName": "string",
          "version": "string",
          "requestedPermissions": false,
          "appId": "string",
          "packageId": "string"
        }
      ],
      "trafficRuleList": [
        {
          "trafficRuleId": "string",
          "filterType": "string",
          "priority": 0,
          "trafficFilter": [
            {
              "srcAddress": [
                "string"
              ],
              "dstAddress": [
                "string"
              ],
              "srcPort": [
                "string"
              ],
              "dstPort": [
                "string"
              ],
              "protocol": [
                "string"
              ],
              "tag": [
                "string"
              ],
              "srcTunnelAddress": [
                "string"
              ],
              "tgtTunnelAddress": [
                "string"
              ],
              "srcTunnelPort": [
                "string"
              ],
              "dstTunnelPort": [
                "string"
              ],
              "qCI": 0,
              "dSCP": 0,
              "tC": 0
            }
          ],
          "action": "string",
          "dstInterface": [
            {
              "interfaceType": "string",
              "tunnelInfo": {
                "tunnelType": "string",
                "tunnelDstAddress": "string",
                "tunnelSrcAddress": "string",
                "tunnelSpecificData": "string"
              },
              "srcMacAddress": "string",
              "dstMacAddress": "string",
              "dstIpAddress": "string"
            }
          ]
        }
      ],
      "dnsRuleList": [
        {
          "dnsRuleId": "string",
          "domainName": "string",
          "ipAddressType": "string",
          "ipAddress": "string",
          "ttl": "string"
        }
      ]
    },
    "scriptList": [
      {
        "id": "string",
        "name": "string",
        "scriptFileId": "string",
        "createTime": "2021-12-29T07:10:56.154Z"
      }
    ],
    "helmChartList": [
      {
        "id": "string",
        "name": "string",
        "helmChartFileId": "string",
        "createTime": "2021-12-29T07:10:56.162Z",
        "applicationId": "string",
        "helmChartFileList": [
          {
            "name": "string",
            "innerPath": "string",
            "children": [
              {}
            ],
            "content": "string",
            "file": false
          }
        ]
      }
    ],
    "instantiateInfo": {
      "operationId": "string",
      "appPackageId": "string",
      "distributedMecHost": "string",
      "mepmPackageId": "string",
      "appInstanceId": "string",
      "status": "PACKAGE_GENERATING",
      "log": "string",
      "instantiateTime": "2021-12-29T07:10:56.162Z",
      "pods": [
        {
          "name": "string",
          "podStatus": "string",
          "eventsInfo": "string",
          "containerList": [
            {
              "name": "string",
              "cpuUsage": "string",
              "memUsage": "string",
              "diskUsage": "string"
            }
          ]
        }
      ],
      "serviceList": [
        {
          "name": "string",
          "type": "string",
          "servicePortList": [
            {
              "port": "string",
              "targetPort": "string",
              "nodePort": "string"
            }
          ]
        }
      ]
    }
  }
}
```

**Example response**
```
200 OK
true
```

## 4. Mep-hosts
Server of build and test or deploy app
### 4.1 GET all host
Query all host.
```
Resource URI: /mec/developer/v2/mephosts
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|name|name|query param|yes|
|vimType|vim type|query param|yes|
|architecture|architecture|query param|yes|
|limit|limit|query param|yes|
|offset|offset|query param|yes|

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "lcmIp": "string",
    "lcmProtocol": "string",
    "lcmPort": 0,
    "architecture": "string",
    "status": "NORMAL",
    "mecHostIp": "string",
    "vimType": "OpenStack",
    "mecHostUserName": "string",
    "mecHostPassword": "string",
    "mecHostPort": 0,
    "userId": "string",
    "configId": "string",
    "networkParameter": "string",
    "resource": "string",
    "address": "string"
  }
]
```

### 4.2 GET one host
Query  host by id.
```
Resource URI: /mec/developer/v2/mephosts/{mephostId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|mephostId|hostid|path param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "lcmIp": "string",
  "lcmProtocol": "string",
  "lcmPort": 0,
  "architecture": "string",
  "status": "NORMAL",
  "mecHostIp": "string",
  "vimType": "OpenStack",
  "mecHostUserName": "string",
  "mecHostPassword": "string",
  "mecHostPort": 0,
  "userId": "string",
  "configId": "string",
  "networkParameter": "string",
  "resource": "string",
  "address": "string"
}
```

### 4.3 POST create one host
Create one host.
```
Resource URI: /mec/developer/v2/mephosts/
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|MepHost|entityclass|bodyparam|yes|

```
MepHost
{
  "name": "string",
  "lcmIp": "string",
  "lcmProtocol": "string",
  "lcmPort": 0,
  "architecture": "string",
  "status": "NORMAL",
  "mecHostIp": "string",
  "vimType": "OpenStack",
  "mecHostUserName": "string",
  "mecHostPassword": "string",
  "mecHostPort": 0,
  "userId": "string",
  "configId": "string",
  "networkParameter": "string",
  "resource": "string",
  "address": "string"
}
```
**Example response**
```
200 OK
true
```

### 4.4 DELETE one host
Delete one host.
```
Resource URI: /mec/developer/v2/mephosts/{mephostId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|mephostId|hostid|pathparam|yes|

**Example response**
```
200 OK
true
```

### 4.5 PUT modify one host
modify one host.
```
Resource URI: /mec/developer/v2/mephosts/{mephostId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|mephostId|hostid|pathparam|yes|
|MepHost|entityclass|bodyparam|yes|

```
MepHost
{
  "id": "string",
  "name": "string",
  "lcmIp": "string",
  "lcmProtocol": "string",
  "lcmPort": 0,
  "architecture": "string",
  "status": "NORMAL",
  "mecHostIp": "string",
  "vimType": "OpenStack",
  "mecHostUserName": "string",
  "mecHostPassword": "string",
  "mecHostPort": 0,
  "userId": "string",
  "configId": "string",
  "networkParameter": "string",
  "resource": "string",
  "address": "string"
}
```
**Example response**
```
200 OK
true
```

### 4.6 GET host logs
get host logs.
```
Resource URI: /mec/developer/v2/mephosts/{mephostId}/logs
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|hostId|hostid|pathparam|yes|

**Example response**
```
200 OK
[
  {
    "logId": "string",
    "hostIp": "string",
    "userName": "string",
    "userId": "string",
    "projectId": "string",
    "projectName": "string",
    "appInstancesId": "string",
    "deployTime": "string",
    "status": "NORMAL",
    "operation": "string",
    "hostId": "string"
  }
]
```

### 4.7 POST upload config file
upload host config file
```
Resource URI: /mec/developer/v2/mephosts/action/upload-config-file
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|file|config file|form data|yes|

**Example response**
```
200 OK
{
  "fileId": "string",
  "fileName": "string",
  "url": "string",
  "userId": "string",
  "uploadDate": "2021-12-29T07:47:58.763Z",
  "filePath": "string",
  "temp": false
}
```

## 5. Capability-groups
capability group of edge applications
### 5.1 POST create group
Create one Capability group.
```
Resource URI: /mec/developer/v2/capability-groups
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|CapabilityGroup|entityclass|body param|yes|

```
{
  "id": "string",
  "name": "string",
  "description": "string",
  "nameEn": "string",
  "descriptionEn": "string",
  "type": "string",
  "iconFileId": "string",
  "author": "string",
  "createTime": 0,
  "updateTime": 0,
  "parent": {}
}
```
**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "description": "string",
  "nameEn": "string",
  "descriptionEn": "string",
  "type": "string",
  "iconFileId": "string",
  "author": "string",
  "createTime": 0,
  "updateTime": 0,
  "parent": {}
}
```

### 5.2 GET all group
get all group.
```
Resource URI: /mec/developer/v2/capability-groups/
```

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "description": "string",
    "nameEn": "string",
    "descriptionEn": "string",
    "type": "string",
    "iconFileId": "string",
    "author": "string",
    "createTime": 0,
    "updateTime": 0,
    "parent": {}
  }
]
```

### 5.3 GET one group
get one group
```
Resource URI: /mec/developer/v2/capability-groups/{id}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|id|group id|path param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "description": "string",
  "nameEn": "string",
  "descriptionEn": "string",
  "type": "string",
  "iconFileId": "string",
  "author": "string",
  "createTime": 0,
  "updateTime": 0,
  "parent": {}
}
```

### 5.4 DELETE one group
Delete one group by id
```
Resource URI: /mec/developer/v2/capability-groups/{id}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|id|group id|path param|yes|

**Example response**
```
200 OK
true.
```

## 6. Upload-files
This part is to configure the app, perform app deployment, and test the api for file operations
### 6.1 GET one file
Get one file
```
Resource URI: /mec/developer/v2/upload-files/{fileId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|fileId|fileid|path param|yes|

**Example response**
```
200 OK
{
  "fileId": "string",
  "fileName": "string",
  "url": "string",
  "userId": "string",
  "uploadDate": "2021-12-29T08:12:37.729Z",
  "filePath": "string",
  "temp": false
}
```

### 6.2 POST upload one file
Upload  file
```
Resource URI: /mec/developer/v2/upload-files
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|file|MultipartFileclass|request part|yes|
|flleType|file type|query param|yes|

**Example response**
```
200 OK
{
  "fileId": "string",
  "fileName": "string",
  "url": "string",
  "userId": "string",
  "uploadDate": "2020-09-14T09:03:17.084Z",
  "filePath": "string",
  "temp": false
}
```

### 6.3 POST get sample code
Get sample code.
```
Resource URI: /mec/developer/v2/upload-files/action/download-sample-code
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|apiFileIds|apifileid list|body param|yes||

```
List<String>
[
  "string"
]
```
**Example response**
```
200 OK
byte array output
```

### 6.4 GET file stream
Get file return as stream
```
Resource URI: /mec/developer/v2/upload-files/{fileId}/action/get-file-stream
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|fileId|file id|path param |yes|

**Example response**
```
200 OK
binary output.
```

### 6.5 GET sdk code
Get sdk code
```
Resource URI: /mec/developer/v2/upload-files/{fileId}/action/download-sdk
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|fileId|file id|path param |yes|
|lan|sdk codeLanguage|path param |yes|

**Example response**
```
200 OK
binary output
```

### 6.6 POST sample content
query file content
```
Resource URI: /mec/developer/v2/upload-files/action/get-sample-code-content
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|apiFileIds|apiFileIds|body param |yes|

**Example response**
```
200 OK
String output
```

### 6.7 POST sample structure
post pkg structure
```
Resource URI: /mec/developer/v2/upload-files/action/get-sample-code-structure
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|apiFileIds|file id arrays|body param |yes|

**Example response**
```
200 OK
{
  "name": "string",
  "id": "string",
  "children": [
    {}
  ],
  "parent": false
}
```

### 6.8 DELETE one file
post pkg structure
```
Resource URI: /mec/developer/v2/upload-files/{fileId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|fileId|file id|path param |yes|

**Example response**
```
200 OK
true
```

## 7. Capabilities
capability of edge applications
### 7.1 POST create capability
create capability
```
Resource URI: /mec/developer/v2/capabilities/
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|Capability|Capability|body param|yes|

```
Capability:
{
  "id": "string",
  "name": "string",
  "nameEn": "string",
  "version": "string",
  "description": "string",
  "descriptionEn": "string",
  "provider": "string",
  "apiFileId": "string",
  "guideFileId": "string",
  "guideFileIdEn": "string",
  "uploadTime": 0,
  "port": 0,
  "host": "string",
  "protocol": "string",
  "appId": "string",
  "packageId": "string",
  "userId": "string",
  "selectCount": 0,
  "iconFileId": "string",
  "author": "string",
  "experienceUrl": "string",
  "group": {
    "id": "string",
    "name": "string",
    "description": "string",
    "nameEn": "string",
    "descriptionEn": "string",
    "type": "string",
    "iconFileId": "string",
    "author": "string",
    "createTime": 0,
    "updateTime": 0,
    "parent": {}
  },
  "groupId": "string"
}
```
**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "nameEn": "string",
  "version": "string",
  "description": "string",
  "descriptionEn": "string",
  "provider": "string",
  "apiFileId": "string",
  "guideFileId": "string",
  "guideFileIdEn": "string",
  "uploadTime": 0,
  "port": 0,
  "host": "string",
  "protocol": "string",
  "appId": "string",
  "packageId": "string",
  "userId": "string",
  "selectCount": 0,
  "iconFileId": "string",
  "author": "string",
  "experienceUrl": "string",
  "group": {
    "id": "string",
    "name": "string",
    "description": "string",
    "nameEn": "string",
    "descriptionEn": "string",
    "type": "string",
    "iconFileId": "string",
    "author": "string",
    "createTime": 0,
    "updateTime": 0,
    "parent": {}
  },
  "groupId": "string"
}
```

### 7.2 GET all capability
GET all capabilities
```
Resource URI: /mec/developer/v2/capabilities/
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|filterType|filterType|query param|yes|

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "nameEn": "string",
    "version": "string",
    "description": "string",
    "descriptionEn": "string",
    "provider": "string",
    "apiFileId": "string",
    "guideFileId": "string",
    "guideFileIdEn": "string",
    "uploadTime": 0,
    "port": 0,
    "host": "string",
    "protocol": "string",
    "appId": "string",
    "packageId": "string",
    "userId": "string",
    "selectCount": 0,
    "iconFileId": "string",
    "author": "string",
    "experienceUrl": "string",
    "group": {
      "id": "string",
      "name": "string",
      "description": "string",
      "nameEn": "string",
      "descriptionEn": "string",
      "type": "string",
      "iconFileId": "string",
      "author": "string",
      "createTime": 0,
      "updateTime": 0,
      "parent": {}
    },
    "groupId": "string"
  }
]
```

### 7.3 GET one capability
query one capability
```
Resource URI: /mec/developer/v2/capabilities/{id}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|id|id|path param|yes|

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "nameEn": "string",
    "version": "string",
    "description": "string",
    "descriptionEn": "string",
    "provider": "string",
    "apiFileId": "string",
    "guideFileId": "string",
    "guideFileIdEn": "string",
    "uploadTime": 0,
    "port": 0,
    "host": "string",
    "protocol": "string",
    "appId": "string",
    "packageId": "string",
    "userId": "string",
    "selectCount": 0,
    "iconFileId": "string",
    "author": "string",
    "experienceUrl": "string",
    "group": {
      "id": "string",
      "name": "string",
      "description": "string",
      "nameEn": "string",
      "descriptionEn": "string",
      "type": "string",
      "iconFileId": "string",
      "author": "string",
      "createTime": 0,
      "updateTime": 0,
      "parent": {}
    },
    "groupId": "string"
  }
]
```

### 7.4 DELETE one capability
Delete one capability
```
Resource URI: /mec/developer/v2/capabilities/{id}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|id|id|path param|yes|

**Example response**
```
200 OK
true
```

### 7.5 PUT one capability
update one capability
```
Resource URI: /mec/developer/v2/capabilities/{id}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|id|id|path param|yes|
|capability|capability|body param|yes|

```
capability:
{
  "id": "string",
  "name": "string",
  "nameEn": "string",
  "version": "string",
  "description": "string",
  "descriptionEn": "string",
  "provider": "string",
  "apiFileId": "string",
  "guideFileId": "string",
  "guideFileIdEn": "string",
  "uploadTime": 0,
  "port": 0,
  "host": "string",
  "protocol": "string",
  "appId": "string",
  "packageId": "string",
  "userId": "string",
  "selectCount": 0,
  "iconFileId": "string",
  "author": "string",
  "experienceUrl": "string",
  "group": {
    "id": "string",
    "name": "string",
    "description": "string",
    "nameEn": "string",
    "descriptionEn": "string",
    "type": "string",
    "iconFileId": "string",
    "author": "string",
    "createTime": 0,
    "updateTime": 0,
    "parent": {}
  },
  "groupId": "string"
}
```
**Example response**
```
200 OK
{
    "id": "string",
    "name": "string",
    "nameEn": "string",
    "version": "string",
    "description": "string",
    "descriptionEn": "string",
    "provider": "string",
    "apiFileId": "string",
    "guideFileId": "string",
    "guideFileIdEn": "string",
    "uploadTime": 0,
    "port": 0,
    "host": "string",
    "protocol": "string",
    "appId": "string",
    "packageId": "string",
    "userId": "string",
    "selectCount": 0,
    "iconFileId": "string",
    "author": "string",
    "experienceUrl": "string",
    "group": {
      "id": "string",
      "name": "string",
      "description": "string",
      "nameEn": "string",
      "descriptionEn": "string",
      "type": "string",
      "iconFileId": "string",
      "author": "string",
      "createTime": 0,
      "updateTime": 0,
      "parent": {}
    },
    "groupId": "string"
  }
```

## 8. Capability-Groups Query
Capability-Groups query
### 8.1 GET group by type
query group by type
```
Resource URI: /mec/developer/v2/query/capability-groups/type/{type}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|type|group type|path param|yes|

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "description": "string",
    "nameEn": "string",
    "descriptionEn": "string",
    "type": "string",
    "iconFileId": "string",
    "author": "string",
    "createTime": 0,
    "updateTime": 0,
    "parent": {}
  }
]
```

## 9. Flavors
vm flavor configuration
### 9.1 GET all flavor
Get all flavor
```
Resource URI: /mec/developer/v2/flavor
```

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "description": "string",
    "architecture": "string",
    "cpu": 0,
    "memory": 0,
    "systemDiskSize": 0,
    "dataDiskSize": 0,
    "gpuExtraInfo": "string",
    "otherExtraInfo": "string"
  }
]
```

### 9.2 POST create one flavor
create flavor
```
Resource URI: /mec/developer/v2/flavors
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|flavor|flavor|body param|yes|

```
flavor
{
  "name": "string",
  "description": "string",
  "architecture": "string",
  "cpu": 0,
  "memory": 0,
  "systemDiskSize": 0,
  "dataDiskSize": 0,
  "gpuExtraInfo": "string",
  "otherExtraInfo": "string"
}
```

**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "description": "string",
  "architecture": "string",
  "cpu": 0,
  "memory": 0,
  "systemDiskSize": 0,
  "dataDiskSize": 0,
  "gpuExtraInfo": "string",
  "otherExtraInfo": "string"
}
```

### 9.3 GET one flavor
get one flavor
```
Resource URI: /mec/developer/v2/flavors/{flavorId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|flavorId|flavorId|query param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "description": "string",
  "architecture": "string",
  "cpu": 0,
  "memory": 0,
  "systemDiskSize": 0,
  "dataDiskSize": 0,
  "gpuExtraInfo": "string",
  "otherExtraInfo": "string"
}
```

### 9.4 DELETE one flavor
delete one flavor
```
Resource URI: /mec/developer/v2/flavors/{flavorId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|flavorId|flavorId|query param|yes|

**Example response**
```
200 OK
true
```

## 10. AppScript
some script files about application
### 10.1 POST upload script file
upload script file
```
Resource URI: /mec/developer/v2/applications/{applicationId}/scripts
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|application id|pathparam|yes|
|file|file|formdata param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "scriptFileId": "string",
  "createTime": "2021-12-29T13:40:01.419Z"
}
```

## 11. Health
health Check
### 11.1 GET health check
Get health check
```
Resource URI: /health
```

**Example response**
```
200 OK
'ok'.
```
## 12. anti-affinity group
Some operation about affinitygroup for vm app application.
### 12.1 GET all anti-affinity Groups
Query all anti-affinity Groups
```
Resource URI: /mec/developer/v2/applications/{applicationId}/anti-affinity-groups?vmId={vmId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|vmId|vmId|request param|no|

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "description": "string",
    "vmIdList": [
      "string"
    ]
  }
]
```
### 12.2 POST create anti-affinity Group
Create anti-affinity Group
```
Resource URI: /mec/developer/v2/applications/{applicationId}/anti-affinity-groups
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|name|name of the anti-affinity group|body param|yes|
|description|description of the anti-affinity group|body param|yes|
|vmIdList|List of vm Ids of the anti-affinity group|body param|yes|

```
anti-affinity Group
  {
    "id": "string",
    "name": "string",
    "description": "string",
    "vmIdList": [
      "string"
    ]
  }
```
**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "description": "string",
  "vmIdList": [
    "string"
  ]
}

```

### 12.3 PUT anti-affinity Group
Update anti-affinity Group
```
Resource URI: /mec/developer/v2/applications/{applicationId}/anti-affinity-groups/{antiaffinitygroupId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|antiaffinitygroupId|anti-affinity group Id|path param|yes|
|name|name of the anti-affinity group|body param|yes|
|description|description of the anti-affinity group|body param|yes|
|vmIdList|List of vm Ids of the anti-affinity group|body param|yes|

```
anti-affinity Group
  {
    "id": "string",
    "name": "string",
    "description": "string",
    "vmIdList": [
      "string"
    ]
  }
```
**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "description": "string",
  "vmIdList": [
    "string"
  ]
}

```
### 12.4 DELETE anti-affinity Group
Delete anti-affinity Group
```
Resource URI: /mec/developer/v2/applications/{applicationId}/anti-affinity-groups/{antiaffinitygroupId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|antiaffinitygroupId|anti-affinity group Id|path param|yes|

**Example response**
```
200 OK
true
```

## 13. VmApp
some operation about vm app
### 13.1 GET all vm
query all vm
```
Resource URI: /mec/developer/v2/applications/{applicationId}/vms
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "flavorId": "string",
    "imageId": 0,
    "targetImageId": 0,
    "vmCertificate": {
      "certificateType": "string",
      "pwdCertificate": {
        "password": "string",
        "username": "string"
      },
      "keyPairCertificate": {
        "keyPairId": "string"
      }
    },
    "userData": "string",
    "portList": [
      {
        "id": "string",
        "name": "string",
        "description": "string",
        "networkName": "string"
      }
    ],
    "status": "NOT_DEPLOY",
    "areaZone": "string",
    "flavorExtraSpecs": "string",
    "vmInstantiateInfo": {
      "operationId": "string",
      "appPackageId": "string",
      "distributedMecHost": "string",
      "mepmPackageId": "string",
      "appInstanceId": "string",
      "vmInstanceId": "string",
      "status": "PACKAGE_GENERATING",
      "instantiateTime": "2021-12-29T13:52:32.321Z",
      "log": "string",
      "vncUrl": "string",
      "portInstanceList": [
        {
          "networkName": "string",
          "ipAddress": "string"
        }
      ]
    },
    "imageExportInfo": {
      "operationId": "string",
      "imageInstanceId": "string",
      "name": "string",
      "imageFileName": "string",
      "format": "string",
      "checkSum": "string",
      "status": "IMAGE_CREATING",
      "downloadUrl": "string",
      "imageSize": "string",
      "createTime": "2021-12-29T13:52:32.321Z",
      "log": "string"
    }
  }
]
```

### 13.2 POST create vm
create one vm
```
Resource URI: /mec/developer/v2/applications/{applicationId}/vms
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|virtualMachine|virtualMachine|body param|yes|

```
virtualMachine:
{
  "name": "string",
  "flavorId": "string",
  "imageId": 0,
  "targetImageId": 0,
  "vmCertificate": {
    "certificateType": "string",
    "pwdCertificate": {
      "password": "string",
      "username": "string"
    },
    "keyPairCertificate": {
      "keyPairId": "string"
    }
  },
  "userData": "string",
  "portList": [
    {
      "id": "string",
      "name": "string",
      "description": "string",
      "networkName": "string"
    }
  ],
  "flavorExtraSpecs": "string"
}
```
**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "flavorId": "string",
  "imageId": 0,
  "targetImageId": 0,
  "vmCertificate": {
    "certificateType": "string",
    "pwdCertificate": {
      "password": "string",
      "username": "string"
    },
    "keyPairCertificate": {
      "keyPairId": "string"
    }
  },
  "userData": "string",
  "portList": [
    {
      "id": "string",
      "name": "string",
      "description": "string",
      "networkName": "string"
    }
  ],
  "status": "NOT_DEPLOY",
  "areaZone": "string",
  "flavorExtraSpecs": "string",
  "vmInstantiateInfo": {
    "operationId": "string",
    "appPackageId": "string",
    "distributedMecHost": "string",
    "mepmPackageId": "string",
    "appInstanceId": "string",
    "vmInstanceId": "string",
    "status": "PACKAGE_GENERATING",
    "instantiateTime": "2021-12-29T13:52:32.321Z",
    "log": "string",
    "vncUrl": "string",
    "portInstanceList": [
      {
        "networkName": "string",
        "ipAddress": "string"
      }
    ]
  },
  "imageExportInfo": {
    "operationId": "string",
    "imageInstanceId": "string",
    "name": "string",
    "imageFileName": "string",
    "format": "string",
    "checkSum": "string",
    "status": "IMAGE_CREATING",
    "downloadUrl": "string",
    "imageSize": "string",
    "createTime": "2021-12-29T13:52:32.321Z",
    "log": "string"
  }
}
```

### 13.3 GET one vm
get one vm
```
Resource URI: /mec/developer/v2/applications/{applicationId}/vms/{vmId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|vmId|vmId|path param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "flavorId": "string",
  "imageId": 0,
  "targetImageId": 0,
  "vmCertificate": {
    "certificateType": "string",
    "pwdCertificate": {
      "password": "string",
      "username": "string"
    },
    "keyPairCertificate": {
      "keyPairId": "string"
    }
  },
  "userData": "string",
  "portList": [
    {
      "id": "string",
      "name": "string",
      "description": "string",
      "networkName": "string"
    }
  ],
  "status": "NOT_DEPLOY",
  "areaZone": "string",
  "flavorExtraSpecs": "string",
  "vmInstantiateInfo": {
    "operationId": "string",
    "appPackageId": "string",
    "distributedMecHost": "string",
    "mepmPackageId": "string",
    "appInstanceId": "string",
    "vmInstanceId": "string",
    "status": "PACKAGE_GENERATING",
    "instantiateTime": "2021-12-29T13:52:32.321Z",
    "log": "string",
    "vncUrl": "string",
    "portInstanceList": [
      {
        "networkName": "string",
        "ipAddress": "string"
      }
    ]
  },
  "imageExportInfo": {
    "operationId": "string",
    "imageInstanceId": "string",
    "name": "string",
    "imageFileName": "string",
    "format": "string",
    "checkSum": "string",
    "status": "IMAGE_CREATING",
    "downloadUrl": "string",
    "imageSize": "string",
    "createTime": "2021-12-29T13:52:32.321Z",
    "log": "string"
  }
}
```

### 13.4 PUT modify vm
modify vm 
```
Resource URI: /mec/developer/v2/applications/{applicationId}/vms/{vmId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|vmId|vmId|path param|yes|
|virtualMachine|virtualMachine|body param|yes|

```
virtualMachine:
{
  "id": "string",
  "name": "string",
  "flavorId": "string",
  "imageId": 0,
  "targetImageId": 0,
  "vmCertificate": {
    "certificateType": "string",
    "pwdCertificate": {
      "password": "string",
      "username": "string"
    },
    "keyPairCertificate": {
      "keyPairId": "string"
    }
  },
  "userData": "string",
  "portList": [
    {
      "id": "string",
      "name": "string",
      "description": "string",
      "networkName": "string"
    }
  ],
  "status": "NOT_DEPLOY",
  "areaZone": "string",
  "flavorExtraSpecs": "string"
}
```

**Example response**
```
200 OK
true
```

### 13.5 DELETE one vm
delete vm 
```
Resource URI: /mec/developer/v2/applications/{applicationId}/vms/{vmId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|vmId|vmId|path param|yes|

**Example response**
```
200 OK
true
```

## 14. Capability-group stats
query group stats
### 14.1 GET group stats
Get group stats
```
Resource URI: /mec/developer/v2/capability-group-stats/
```

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "description": "string",
    "nameEn": "string",
    "descriptionEn": "string",
    "type": "string",
    "iconFileId": "string",
    "author": "string",
    "createTime": 0,
    "updateTime": 0,
    "parent": {
      "id": "string",
      "name": "string",
      "description": "string",
      "nameEn": "string",
      "descriptionEn": "string",
      "type": "string",
      "iconFileId": "string",
      "author": "string",
      "createTime": 0,
      "updateTime": 0,
      "parent": {}
    },
    "capabilityCount": 0
  }
]
```

## 15. AppConfiguration
This part is about the api for application configuration
### 15.1 GET app cert
get app cert
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/appcertificate
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 Ok
{
  "ak": "string",
  "sk": "string"
}
```

### 15.2 POST create app cert
create app cert
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/appcertificate
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|AppCeriticate|AppCeriticate|body param|yes|
|applicationId|applicationId|path param|yes|

```
AppCeriticate：
{
  "ak": "string",
  "sk": "string"
}
```
**Example response**
```
200 OK
{
  "ak": "string",
  "sk": "string"
}
```

### 15.3 PUT app cert
modify app cert
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/appcertificate
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|AppCeriticate|AppCeriticate|body param|yes|

```
AppCeriticate：
{
  "ak": "string",
  "sk": "string"
}
```
**Example response**
```
200 OK
true
```

### 15.4 DELETE app cert
delete cert
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/appcertificate
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 OK
true
```

### 15.5 GET all dns
get all dns rule
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/dnsrules
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 Ok
[
  {
    "dnsRuleId": "string",
    "domainName": "string",
    "ipAddressType": "string",
    "ipAddress": "string",
    "ttl": "string"
  }
]
```

### 15.6 POST create dns
create dns
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/dnsrules
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|DnsRule|DnsRule|body param|yes|
|applicationId|applicationId|path param|yes|

```
DnsRule：
{
    "dnsRuleId": "string",
    "domainName": "string",
    "ipAddressType": "string",
    "ipAddress": "string",
    "ttl": "string"
  }
```
**Example response**
```
200 OK
{
    "dnsRuleId": "string",
    "domainName": "string",
    "ipAddressType": "string",
    "ipAddress": "string",
    "ttl": "string"
  }
```

### 15.7 PUT modify dns
modify dns
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/dnsrules/{ruleId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|DnsRule|DnsRule|body param|yes|
|ruleId|ruleId|path param|yes|
|applicationId|applicationId|path param|yes|

```
DnsRule：
{
    "dnsRuleId": "string",
    "domainName": "string",
    "ipAddressType": "string",
    "ipAddress": "string",
    "ttl": "string"
  }
```
**Example response**
```
200 OK
true
```

### 15.8 DELETE dns
delete dns
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/dnsrules/{ruleId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|ruleId|ruleId|path param|yes|

**Example response**
```
200 OK
true
```

### 15.9 GET all produced svc
get all serviceProduced
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/serviceproduceds
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 Ok
[
  {
    "appServiceProducedId": "string",
    "oneLevelName": "string",
    "oneLevelNameEn": "string",
    "twoLevelName": "string",
    "description": "string",
    "apiFileId": "string",
    "guideFileId": "string",
    "iconFileId": "string",
    "serviceName": "string",
    "internalPort": 0,
    "version": "string",
    "protocol": "string",
    "author": "string",
    "experienceUrl": "string",
    "dnsRuleIdList": [
      "string"
    ],
    "trafficRuleIdList": [
      "string"
    ]
  }
]
```

### 15.10 POST create produced svc
create produces svc
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/serviceproduceds
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|ServiceProduced|ServiceProduced|body param|yes|
|applicationId|applicationId|path param|yes|

```
ServiceProduced：
{
  "appServiceProducedId": "string",
  "oneLevelName": "string",
  "oneLevelNameEn": "string",
  "twoLevelName": "string",
  "description": "string",
  "apiFileId": "string",
  "guideFileId": "string",
  "iconFileId": "string",
  "serviceName": "string",
  "internalPort": 0,
  "version": "string",
  "protocol": "string",
  "author": "string",
  "experienceUrl": "string",
  "dnsRuleIdList": [
    "string"
  ],
  "trafficRuleIdList": [
    "string"
  ]
}
```
**Example response**
```
200 OK
{
  "appServiceProducedId": "string",
  "oneLevelName": "string",
  "oneLevelNameEn": "string",
  "twoLevelName": "string",
  "description": "string",
  "apiFileId": "string",
  "guideFileId": "string",
  "iconFileId": "string",
  "serviceName": "string",
  "internalPort": 0,
  "version": "string",
  "protocol": "string",
  "author": "string",
  "experienceUrl": "string",
  "dnsRuleIdList": [
    "string"
  ],
  "trafficRuleIdList": [
    "string"
  ]
}
```

### 15.11 PUT modify produced svc
modify produced svc
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/serviceproduceds/{appServiceProducedId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|ServiceProduced|ServiceProduced|body param|yes|
|appServiceProducedId|appServiceProducedId|path param|yes|
|applicationId|applicationId|path param|yes|

```
ServiceProduced：
{
  "appServiceProducedId": "string",
  "oneLevelName": "string",
  "oneLevelNameEn": "string",
  "twoLevelName": "string",
  "description": "string",
  "apiFileId": "string",
  "guideFileId": "string",
  "iconFileId": "string",
  "serviceName": "string",
  "internalPort": 0,
  "version": "string",
  "protocol": "string",
  "author": "string",
  "experienceUrl": "string",
  "dnsRuleIdList": [
    "string"
  ],
  "trafficRuleIdList": [
    "string"
  ]
}
```
**Example response**
```
200 OK
true
```

### 15.12 DELETE produced svc
delete produced svc
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/serviceproduceds/{appServiceProducedId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|appServiceProducedId|appServiceProducedId|path param|yes|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 OK
true
```

### 15.13 GET all required svc
get all serviceRequired
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/servicerequireds
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 Ok
[
  {
    "id": "string",
    "oneLevelName": "string",
    "oneLevelNameEn": "string",
    "twoLevelName": "string",
    "twoLevelNameEn": "string",
    "serName": "string",
    "version": "string",
    "requestedPermissions": false,
    "appId": "string",
    "packageId": "string"
  }
]
```

### 15.14 POST create required svc
create required svc
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/servicerequireds
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|ServiceRequired|ServiceRequired|body param|yes|
|applicationId|applicationId|path param|yes|

```
ServiceRequired：
 {
    "id": "string",
    "oneLevelName": "string",
    "oneLevelNameEn": "string",
    "twoLevelName": "string",
    "twoLevelNameEn": "string",
    "serName": "string",
    "version": "string",
    "requestedPermissions": false,
    "appId": "string",
    "packageId": "string"
 }
```
**Example response**
```
200 OK
 {
    "id": "string",
    "oneLevelName": "string",
    "oneLevelNameEn": "string",
    "twoLevelName": "string",
    "twoLevelNameEn": "string",
    "serName": "string",
    "version": "string",
    "requestedPermissions": false,
    "appId": "string",
    "packageId": "string"
  }
```

### 15.15 PUT modify required svc
modify required svc
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/servicerequireds/{serName}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|ServiceRequired|ServiceRequired|body param|yes|
|serName|serName|path param|yes|
|applicationId|applicationId|path param|yes|

```
ServiceRequired：
{
    "id": "string",
    "oneLevelName": "string",
    "oneLevelNameEn": "string",
    "twoLevelName": "string",
    "twoLevelNameEn": "string",
    "serName": "string",
    "version": "string",
    "requestedPermissions": false,
    "appId": "string",
    "packageId": "string"
}
```
**Example response**
```
200 OK
true
```

### 15.16 DELETE required svc
delete required svc
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/serviceproduceds/{serviceRequiredId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|serviceRequiredId|serviceRequiredId|path param|yes|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 OK
true
```

### 15.17 GET all traffic rule
get all traffic rule
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/trafficrules
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 Ok
[
  {
    "trafficRuleId": "string",
    "filterType": "string",
    "priority": 0,
    "trafficFilter": [
      {
        "srcAddress": [
          "string"
        ],
        "dstAddress": [
          "string"
        ],
        "srcPort": [
          "string"
        ],
        "dstPort": [
          "string"
        ],
        "protocol": [
          "string"
        ],
        "tag": [
          "string"
        ],
        "srcTunnelAddress": [
          "string"
        ],
        "tgtTunnelAddress": [
          "string"
        ],
        "srcTunnelPort": [
          "string"
        ],
        "dstTunnelPort": [
          "string"
        ],
        "qCI": 0,
        "dSCP": 0,
        "tC": 0
      }
    ],
    "action": "string",
    "dstInterface": [
      {
        "interfaceType": "string",
        "tunnelInfo": {
          "tunnelType": "string",
          "tunnelDstAddress": "string",
          "tunnelSrcAddress": "string",
          "tunnelSpecificData": "string"
        },
        "srcMacAddress": "string",
        "dstMacAddress": "string",
        "dstIpAddress": "string"
      }
    ]
  }
]
```

### 15.18 POST create traffic rule
create traffic rule
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/trafficrules
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|TrafficRule|TrafficRule|body param|yes|
|applicationId|applicationId|path param|yes|

```
TrafficRule：
 {
  "trafficRuleId": "string",
  "filterType": "string",
  "priority": 0,
  "trafficFilter": [
    {
      "srcAddress": [
        "string"
      ],
      "dstAddress": [
        "string"
      ],
      "srcPort": [
        "string"
      ],
      "dstPort": [
        "string"
      ],
      "protocol": [
        "string"
      ],
      "tag": [
        "string"
      ],
      "srcTunnelAddress": [
        "string"
      ],
      "tgtTunnelAddress": [
        "string"
      ],
      "srcTunnelPort": [
        "string"
      ],
      "dstTunnelPort": [
        "string"
      ],
      "qCI": 0,
      "dSCP": 0,
      "tC": 0
    }
  ],
  "action": "string",
  "dstInterface": [
    {
      "interfaceType": "string",
      "tunnelInfo": {
        "tunnelType": "string",
        "tunnelDstAddress": "string",
        "tunnelSrcAddress": "string",
        "tunnelSpecificData": "string"
      },
      "srcMacAddress": "string",
      "dstMacAddress": "string",
      "dstIpAddress": "string"
    }
  ]
}
```
**Example response**
```
200 OK
 {
  "trafficRuleId": "string",
  "filterType": "string",
  "priority": 0,
  "trafficFilter": [
    {
      "srcAddress": [
        "string"
      ],
      "dstAddress": [
        "string"
      ],
      "srcPort": [
        "string"
      ],
      "dstPort": [
        "string"
      ],
      "protocol": [
        "string"
      ],
      "tag": [
        "string"
      ],
      "srcTunnelAddress": [
        "string"
      ],
      "tgtTunnelAddress": [
        "string"
      ],
      "srcTunnelPort": [
        "string"
      ],
      "dstTunnelPort": [
        "string"
      ],
      "qCI": 0,
      "dSCP": 0,
      "tC": 0
    }
  ],
  "action": "string",
  "dstInterface": [
    {
      "interfaceType": "string",
      "tunnelInfo": {
        "tunnelType": "string",
        "tunnelDstAddress": "string",
        "tunnelSrcAddress": "string",
        "tunnelSpecificData": "string"
      },
      "srcMacAddress": "string",
      "dstMacAddress": "string",
      "dstIpAddress": "string"
    }
  ]
}
```

### 15.19 PUT modify traffic rule
modify traffic rule
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/trafficrules/{ruleId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|TrafficRule|TrafficRule|body param|yes|
|ruleId|ruleId|path param|yes|
|applicationId|applicationId|path param|yes|

```
TrafficRule：
{
  "trafficRuleId": "string",
  "filterType": "string",
  "priority": 0,
  "trafficFilter": [
    {
      "srcAddress": [
        "string"
      ],
      "dstAddress": [
        "string"
      ],
      "srcPort": [
        "string"
      ],
      "dstPort": [
        "string"
      ],
      "protocol": [
        "string"
      ],
      "tag": [
        "string"
      ],
      "srcTunnelAddress": [
        "string"
      ],
      "tgtTunnelAddress": [
        "string"
      ],
      "srcTunnelPort": [
        "string"
      ],
      "dstTunnelPort": [
        "string"
      ],
      "qCI": 0,
      "dSCP": 0,
      "tC": 0
    }
  ],
  "action": "string",
  "dstInterface": [
    {
      "interfaceType": "string",
      "tunnelInfo": {
        "tunnelType": "string",
        "tunnelDstAddress": "string",
        "tunnelSrcAddress": "string",
        "tunnelSpecificData": "string"
      },
      "srcMacAddress": "string",
      "dstMacAddress": "string",
      "dstIpAddress": "string"
    }
  ]
}
```
**Example response**
```
200 OK
true
```

### 15.20 DELETE traffic rule
delete traffic rule
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration/trafficrules/{ruleId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|ruleId|ruleId|path param|yes|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 OK
true
```

### 15.21 GET app configuration
query application configuration
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 OK
{
  "appCertificate": {
    "ak": "string",
    "sk": "string"
  },
  "appServiceProducedList": [
    {
      "appServiceProducedId": "string",
      "oneLevelName": "string",
      "oneLevelNameEn": "string",
      "twoLevelName": "string",
      "description": "string",
      "apiFileId": "string",
      "guideFileId": "string",
      "iconFileId": "string",
      "serviceName": "string",
      "internalPort": 0,
      "version": "string",
      "protocol": "string",
      "author": "string",
      "experienceUrl": "string",
      "dnsRuleIdList": [
        "string"
      ],
      "trafficRuleIdList": [
        "string"
      ]
    }
  ],
  "appServiceRequiredList": [
    {
      "id": "string",
      "oneLevelName": "string",
      "oneLevelNameEn": "string",
      "twoLevelName": "string",
      "twoLevelNameEn": "string",
      "serName": "string",
      "version": "string",
      "requestedPermissions": false,
      "appId": "string",
      "packageId": "string"
    }
  ],
  "trafficRuleList": [
    {
      "trafficRuleId": "string",
      "filterType": "string",
      "priority": 0,
      "trafficFilter": [
        {
          "srcAddress": [
            "string"
          ],
          "dstAddress": [
            "string"
          ],
          "srcPort": [
            "string"
          ],
          "dstPort": [
            "string"
          ],
          "protocol": [
            "string"
          ],
          "tag": [
            "string"
          ],
          "srcTunnelAddress": [
            "string"
          ],
          "tgtTunnelAddress": [
            "string"
          ],
          "srcTunnelPort": [
            "string"
          ],
          "dstTunnelPort": [
            "string"
          ],
          "qCI": 0,
          "dSCP": 0,
          "tC": 0
        }
      ],
      "action": "string",
      "dstInterface": [
        {
          "interfaceType": "string",
          "tunnelInfo": {
            "tunnelType": "string",
            "tunnelDstAddress": "string",
            "tunnelSrcAddress": "string",
            "tunnelSpecificData": "string"
          },
          "srcMacAddress": "string",
          "dstMacAddress": "string",
          "dstIpAddress": "string"
        }
      ]
    }
  ],
  "dnsRuleList": [
    {
      "dnsRuleId": "string",
      "domainName": "string",
      "ipAddressType": "string",
      "ipAddress": "string",
      "ttl": "string"
    }
  ]
}
```

### 15.22 PUT app configuration
modify application configuration
```
Resource URI: /mec/developer/v2/applications/{applicationId}/appconfiguration
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|AppConfiguration|AppConfiguration|path param|yes|
|applicationId|applicationId|path param|yes|

```
AppConfiguration:
{
  "appCertificate": {
    "ak": "string",
    "sk": "string"
  },
  "appServiceProducedList": [
    {
      "appServiceProducedId": "string",
      "oneLevelName": "string",
      "oneLevelNameEn": "string",
      "twoLevelName": "string",
      "description": "string",
      "apiFileId": "string",
      "guideFileId": "string",
      "iconFileId": "string",
      "serviceName": "string",
      "internalPort": 0,
      "version": "string",
      "protocol": "string",
      "author": "string",
      "experienceUrl": "string",
      "dnsRuleIdList": [
        "string"
      ],
      "trafficRuleIdList": [
        "string"
      ]
    }
  ],
  "appServiceRequiredList": [
    {
      "id": "string",
      "oneLevelName": "string",
      "oneLevelNameEn": "string",
      "twoLevelName": "string",
      "twoLevelNameEn": "string",
      "serName": "string",
      "version": "string",
      "requestedPermissions": false,
      "appId": "string",
      "packageId": "string"
    }
  ],
  "trafficRuleList": [
    {
      "trafficRuleId": "string",
      "filterType": "string",
      "priority": 0,
      "trafficFilter": [
        {
          "srcAddress": [
            "string"
          ],
          "dstAddress": [
            "string"
          ],
          "srcPort": [
            "string"
          ],
          "dstPort": [
            "string"
          ],
          "protocol": [
            "string"
          ],
          "tag": [
            "string"
          ],
          "srcTunnelAddress": [
            "string"
          ],
          "tgtTunnelAddress": [
            "string"
          ],
          "srcTunnelPort": [
            "string"
          ],
          "dstTunnelPort": [
            "string"
          ],
          "qCI": 0,
          "dSCP": 0,
          "tC": 0
        }
      ],
      "action": "string",
      "dstInterface": [
        {
          "interfaceType": "string",
          "tunnelInfo": {
            "tunnelType": "string",
            "tunnelDstAddress": "string",
            "tunnelSrcAddress": "string",
            "tunnelSpecificData": "string"
          },
          "srcMacAddress": "string",
          "dstMacAddress": "string",
          "dstIpAddress": "string"
        }
      ]
    }
  ],
  "dnsRuleList": [
    {
      "dnsRuleId": "string",
      "domainName": "string",
      "ipAddressType": "string",
      "ipAddress": "string",
      "ttl": "string"
    }
  ]
}
```

**Example response**
```
200 OK
true
```

## 16. Capability-group stats query
This part is about the api for Capability-group stats
### 16.1 GET stats by type 
query group stats by type
```
Resource URI: /mec/developer/v2/query/capability-group-stats/type/{type}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|type|type|path param|yes|

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "description": "string",
    "nameEn": "string",
    "descriptionEn": "string",
    "type": "string",
    "iconFileId": "string",
    "author": "string",
    "createTime": 0,
    "updateTime": 0,
    "parent": {
      "id": "string",
      "name": "string",
      "description": "string",
      "nameEn": "string",
      "descriptionEn": "string",
      "type": "string",
      "iconFileId": "string",
      "author": "string",
      "createTime": 0,
      "updateTime": 0,
      "parent": {}
    },
    "capabilityCount": 0
  }
]
```

## 17. Operation
This part is about the api for application launch
### 17.1 GET one operation
get one application operation
```
Resource URI: /mec/developer/v2/operations//{operationId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|operationId|operationId|path param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "userName": "string",
  "objectType": "APPLICATION",
  "objectId": "string",
  "objectName": "string",
  "operationName": "string",
  "progress": 0,
  "status": "ONGOING",
  "errorMsg": "string",
  "actionStatusList": [
    {
      "id": "string",
      "objectType": "APPLICATION",
      "objectId": "string",
      "actionName": "string",
      "progress": 0,
      "status": "ONGOING",
      "errorMsg": "string",
      "statusLog": "string",
      "updateTime": "string"
    }
  ],
  "createTime": "string",
  "updateTime": "string"
}
```

## 18. Capability query
This part is about the api for query capability
### 18.1 GET capability by groupid
get capability by groupid
```
Resource URI: /mec/developer/v2/query/capabilities/group-id/{groupId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|groupId|groupId|path param|yes|

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "nameEn": "string",
    "version": "string",
    "description": "string",
    "descriptionEn": "string",
    "provider": "string",
    "apiFileId": "string",
    "guideFileId": "string",
    "guideFileIdEn": "string",
    "uploadTime": 0,
    "port": 0,
    "host": "string",
    "protocol": "string",
    "appId": "string",
    "packageId": "string",
    "userId": "string",
    "selectCount": 0,
    "iconFileId": "string",
    "author": "string",
    "experienceUrl": "string",
    "group": {
      "id": "string",
      "name": "string",
      "description": "string",
      "nameEn": "string",
      "descriptionEn": "string",
      "type": "string",
      "iconFileId": "string",
      "author": "string",
      "createTime": 0,
      "updateTime": 0,
      "parent": {}
    },
    "groupId": "string"
  }
]
```

### 18.2 GET capability by en name
query capability by en name
```
Resource URI: /mec/developer/v2/query/capabilities/name-en
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|nameEn|english name|query param|yes|
|limit|limit name|query param|yes|
|offset|offset name|query param|yes|

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "nameEn": "string",
    "version": "string",
    "description": "string",
    "descriptionEn": "string",
    "provider": "string",
    "apiFileId": "string",
    "guideFileId": "string",
    "guideFileIdEn": "string",
    "uploadTime": 0,
    "port": 0,
    "host": "string",
    "protocol": "string",
    "appId": "string",
    "packageId": "string",
    "userId": "string",
    "selectCount": 0,
    "iconFileId": "string",
    "author": "string",
    "experienceUrl": "string",
    "group": {
      "id": "string",
      "name": "string",
      "description": "string",
      "nameEn": "string",
      "descriptionEn": "string",
      "type": "string",
      "iconFileId": "string",
      "author": "string",
      "createTime": 0,
      "updateTime": 0,
      "parent": {}
    },
    "groupId": "string"
  }
]
```

### 18.3 GET capability by name
GET capability by zh name
```
Resource URI: /mec/developer/v2/query/capabilities/name
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|name|chinese name|query param|yes|
|limit|limit name|query param|yes|
|offset|offset name|query param|yes|

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "nameEn": "string",
    "version": "string",
    "description": "string",
    "descriptionEn": "string",
    "provider": "string",
    "apiFileId": "string",
    "guideFileId": "string",
    "guideFileIdEn": "string",
    "uploadTime": 0,
    "port": 0,
    "host": "string",
    "protocol": "string",
    "appId": "string",
    "packageId": "string",
    "userId": "string",
    "selectCount": 0,
    "iconFileId": "string",
    "author": "string",
    "experienceUrl": "string",
    "group": {
      "id": "string",
      "name": "string",
      "description": "string",
      "nameEn": "string",
      "descriptionEn": "string",
      "type": "string",
      "iconFileId": "string",
      "author": "string",
      "createTime": 0,
      "updateTime": 0,
      "parent": {}
    },
    "groupId": "string"
  }
]
```

### 18.4 GET capability by projectid
get capability by projectid
```
Resource URI: /mec/developer/v2/query/capabilities/project-id/{projectId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|projectId|projectId|path param|yes|

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "nameEn": "string",
    "version": "string",
    "description": "string",
    "descriptionEn": "string",
    "provider": "string",
    "apiFileId": "string",
    "guideFileId": "string",
    "guideFileIdEn": "string",
    "uploadTime": 0,
    "port": 0,
    "host": "string",
    "protocol": "string",
    "appId": "string",
    "packageId": "string",
    "userId": "string",
    "selectCount": 0,
    "iconFileId": "string",
    "author": "string",
    "experienceUrl": "string",
    "group": {
      "id": "string",
      "name": "string",
      "description": "string",
      "nameEn": "string",
      "descriptionEn": "string",
      "type": "string",
      "iconFileId": "string",
      "author": "string",
      "createTime": 0,
      "updateTime": 0,
      "parent": {}
    },
    "groupId": "string"
  }
]
```

### 18.5 GET capability by type
query capability by type
```
Resource URI: /mec/developer/v2/query/capabilities/type/{type}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|type|type|path param|yes|

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "nameEn": "string",
    "version": "string",
    "description": "string",
    "descriptionEn": "string",
    "provider": "string",
    "apiFileId": "string",
    "guideFileId": "string",
    "guideFileIdEn": "string",
    "uploadTime": 0,
    "port": 0,
    "host": "string",
    "protocol": "string",
    "appId": "string",
    "packageId": "string",
    "userId": "string",
    "selectCount": 0,
    "iconFileId": "string",
    "author": "string",
    "experienceUrl": "string",
    "group": {
      "id": "string",
      "name": "string",
      "description": "string",
      "nameEn": "string",
      "descriptionEn": "string",
      "type": "string",
      "iconFileId": "string",
      "author": "string",
      "createTime": 0,
      "updateTime": 0,
      "parent": {}
    },
    "groupId": "string"
  }
]
```

## 19. Profile
This part is about the api for profile operation
### 19.1 POST create profile
Create one profile
```
Resource URI: /mec/developer/v2/profiles
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|file|file|request part|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "description": "string",
  "descriptionEn": "string",
  "seq": [
    "string"
  ],
  "appList": [
    "string"
  ],
  "createTime": "2021-12-30T09:19:44.092Z",
  "type": "string",
  "industry": "string",
  "topoFilePath": "string"
}
```

### 19.2 GET download file
GET download file according to file type
```
Resource URI: /mec/developer/v2/profiles/{profileId}/action/download
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|profileId|profileId|path param|yes|
|type|type|query param|no|
|name|name|query param|no|

**Example response**
```
200 OK
byte[]
```

### 19.3 PUT update profile
Update one profile
```
Resource URI: /mec/developer/v2/profiles/{profileId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|file|file|request part|yes|
|profileId|profileId|path param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "description": "string",
  "descriptionEn": "string",
  "seq": [
    "string"
  ],
  "appList": [
    "string"
  ],
  "createTime": "2021-12-30T09:19:44.092Z",
  "type": "string",
  "industry": "string",
  "topoFilePath": "string"
}
```

### 19.4 GET query all profiles
GET query all profiles
```
Resource URI: /mec/developer/v2/profiles
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|name|name|query param|no|
|limit|limit|query param|yes|
|offset|offset|query param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "description": "string",
  "descriptionEn": "string",
  "seq": [
    "string"
  ],
  "appList": [
    "string"
  ],
  "createTime": "2021-12-30T09:19:44.092Z",
  "type": "string",
  "industry": "string",
  "topoFilePath": "string"
}
```

### 19.5 GET query one profile
GET query one profile
```
Resource URI: /mec/developer/v2/profiles/{profileId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|profileId|profileId|path param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "description": "string",
  "descriptionEn": "string",
  "seq": [
    "string"
  ],
  "appList": [
    "string"
  ],
  "createTime": "2021-12-30T09:19:44.092Z",
  "type": "string",
  "industry": "string",
  "topoFilePath": "string"
}
```

### 19.6 DELETE delete one profile
DELETE delete one profile
```
Resource URI: /mec/developer/v2/profiles/{profileId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|profileId|profileId|path param|yes|

**Example response**
```
200 OK
true
```

### 19.7 POST create application by profile id
POST create application by profile id
```
Resource URI: /mec/developer/v2/profiles/{profileId}/create-application
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|profileId|profileId|path param|yes|
|iconFile|iconFile|request part|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "description": "string",
  "version": "string",
  "provider": "string",
  "architecture": "string",
  "appClass": "CONTAINER",
  "type": "string",
  "industry": "string",
  "iconFileId": "string",
  "guideFileId": "string",
  "appCreateType": "INTEGRATED",
  "createTime": "string",
  "status": "CREATED",
  "userId": "string",
  "userName": "string",
  "mepHostId": "string",
  "pkgSpecId": "string",
  "appPackage": {
    "id": "string",
    "appId": "string",
    "packageFileName": "string",
    "packageFilePath": "string"
  },
  "atpTestTaskList": [
    {
      "id": "string",
      "appName": "string",
      "status": "string",
      "createTime": "string"
    }
  ],
  "appConfiguration": {
    "appCertificate": {
      "ak": "string",
      "sk": "string"
    },
    "appServiceProducedList": [
      {
        "appServiceProducedId": "string",
        "oneLevelName": "string",
        "oneLevelNameEn": "string",
        "twoLevelName": "string",
        "description": "string",
        "apiFileId": "string",
        "guideFileId": "string",
        "iconFileId": "string",
        "serviceName": "string",
        "internalPort": 0,
        "version": "string",
        "protocol": "string",
        "author": "string",
        "experienceUrl": "string",
        "dnsRuleIdList": [
          "string"
        ],
        "trafficRuleIdList": [
          "string"
        ]
      }
    ],
    "appServiceRequiredList": [
      {
        "id": "string",
        "oneLevelName": "string",
        "oneLevelNameEn": "string",
        "twoLevelName": "string",
        "twoLevelNameEn": "string",
        "serName": "string",
        "version": "string",
        "requestedPermissions": false,
        "appId": "string",
        "packageId": "string"
      }
    ],
    "trafficRuleList": [
      {
        "trafficRuleId": "string",
        "filterType": "string",
        "priority": 0,
        "trafficFilter": [
          {
            "srcAddress": [
              "string"
            ],
            "dstAddress": [
              "string"
            ],
            "srcPort": [
              "string"
            ],
            "dstPort": [
              "string"
            ],
            "protocol": [
              "string"
            ],
            "tag": [
              "string"
            ],
            "srcTunnelAddress": [
              "string"
            ],
            "tgtTunnelAddress": [
              "string"
            ],
            "srcTunnelPort": [
              "string"
            ],
            "dstTunnelPort": [
              "string"
            ],
            "qCI": 0,
            "dSCP": 0,
            "tC": 0
          }
        ],
        "action": "string",
        "dstInterface": [
          {
            "interfaceType": "string",
            "tunnelInfo": {
              "tunnelType": "string",
              "tunnelDstAddress": "string",
              "tunnelSrcAddress": "string",
              "tunnelSpecificData": "string"
            },
            "srcMacAddress": "string",
            "dstMacAddress": "string",
            "dstIpAddress": "string"
          }
        ]
      }
    ],
    "dnsRuleList": [
      {
        "dnsRuleId": "string",
        "domainName": "string",
        "ipAddressType": "string",
        "ipAddress": "string",
        "ttl": "string"
      }
    ]
  },
  "scriptList": [
    {
      "id": "string",
      "name": "string",
      "scriptFileId": "string",
      "createTime": "2021-12-30T09:19:44.090Z"
    }
  ]
}
```

## 20. VmApp-network
This part is about the api for vm network
### 20.1 GET all network
query all networks
```
Resource URI: /mec/developer/v2/applications/{applicationId}/networks
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "description": "string"
  }
]
```

### 20.2 POST create network
create network
```
Resource URI: /mec/developer/v2/applications/{applicationId}/networks
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|network|network|body param|yes|

```
network
{
    "id": "string",
    "name": "string",
    "description": "string"
}
```

**Example response**
```
200 OK
{
    "id": "string",
    "name": "string",
    "description": "string"
}
```

### 20.3 GET one network
get one network
```
Resource URI: /mec/developer/v2/applications/{applicationId}/networks/{networkId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|networkId|networkId|path param|yes|

**Example response**
```
200 OK
{
    "id": "string",
    "name": "string",
    "description": "string"
}
```

### 20.4 PUT modify network
modify one network
```
Resource URI: /mec/developer/v2/applications/{applicationId}/networks/{networkId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|networkId|networkId|path param|yes|
|network|network|body param|yes|

```
network
{
    "id": "string",
    "name": "string",
    "description": "string"
}
```
**Example response**
```
200 OK
{
    "id": "string",
    "name": "string",
    "description": "string"
}
```

### 20.5 DELETE network
delete network
```
Resource URI: /mec/developer/v2/applications/{applicationId}/networks/{networkId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|networkId|networkId|path param|yes|

**Example response**
```
200 OK
true
```

## 21. UserData
This part is about the api for vm config(userdata)
### 21.1 GET all userdata
query all userdata
```
Resource URI: /mec/developer/v2/user-datas
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|osType|osType|query param|yes|
|pkgSpecId|pkgSpecId|query param|yes|

**Example response**
```
200 OK
string output
```

## 22. Pkg-specs
This part is about the api for vm config(pkg specs)
### 22.1 GET all pkg specs
query all pkg specs
```
Resource URI: /mec/developer/v2/pkg-specs
```

**Example response**
```
200 OK
[
  {
    "id": "string",
    "zhName": "string",
    "enName": "string",
    "specifications": {
      "appdSpecs": {
        "networkNameSpecs": {
          "networkNameN6": "string",
          "networkNameInternet": "string",
          "networkNameMep": "string"
        },
        "userDataFlag": "string",
        "flavorSpecs": "string"
      }
    }
  }
]
```

## 23. VmApp-operation
This part is about the api for vm application operation
### 23.1 POST export image
export vm image
```
Resource URI: /mec/developer/v2/applications/{applicationId}/vms/{vmId}/action/export-image
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|vmId|vmId|path param|yes|

**Example response**
```
200 OK
{
  "operationId": "string"
}
```

### 23.2 GET ssh url
query vm ssh url
```
Resource URI: /mec/developer/v2/applications/{applicationId}/vms/{vmId}/action/ssh
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|vmId|vmId|path param|yes|

**Example response**
```
200 OK
{
  "encoding": "string",
  "id": "string",
  "status": "string",
  "sshAddress": "string"
}
```

### 23.3 GET vnc url
query vm vnc url
```
Resource URI: /mec/developer/v2/applications/{applicationId}/vms/{vmId}/action/vnc
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|vmId|vmId|path param|yes|

**Example response**
```
200 OK
{
  "headers": {
    "string": [
      "string"
    ]
  },
  "body": {},
  "statusCode": "CONTINUE",
  "statusCodeValue": 0
}
```

### 23.4 POST instantiate vm
instantiate vm
```
Resource URI: /mec/developer/v2/applications/{applicationId}/vms/{vmId}/action/launch
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|vmId|vmId|path param|yes|

**Example response**
```
200 OK
{
  "operationId": "string"
}
```

### 23.5 GET merge app file
merge app file
```
Resource URI: /mec/developer/v2/applications/{applicationId}/vms/{vmId}/action/merge-file
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|vmId|vmId|path param|yes|
|fileName|fileName|path param|yes|
|identifier|identifier|path param|yes|

**Example response**
```
200 OK
{
  "headers": {
    "string": [
      "string"
    ]
  },
  "body": {},
  "statusCode": "CONTINUE",
  "statusCodeValue": 0
}
```

### 23.6 POST upload file
upload app file
```
Resource URI: /mec/developer/v2/applications/{applicationId}/vms/{vmId}/action/upload-file
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|vmId|vmId|path param|yes|
|id|id|query param|yes|
|chunkNumber|chunkNumber|query param|yes|
|chunkSize|chunkSize|query param|yes|
|currentChunkSize|currentChunkSize|query param|yes|
|totalSize|totalSize|query param|yes|
|identifier|identifier|query param|yes|
|filename|filename|query param|yes|
|relativePath|relativePath|query param|yes|
|totalChunks|totalChunks|query param|yes|
|type|type|query param|yes|
|file|file|query param|yes|

**Example response**
```
200 OK
true
```

## 24. ContainerApp-operation
This part is about the api for container application operation
### 24.1 GET container ssh url
query container ssh url
```
Resource URI: /mec/developer/v2/applications/{applicationId}/containers/action/ssh
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 OK
{
  "encoding": "string",
  "id": "string",
  "status": "string",
  "sshAddress": "string"
}
```

### 24.2 POST instantiate container
instantiate container application
```
Resource URI: /mec/developer/v2/applications/{applicationId}/containers/action/launch
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 OK
{
  "operationId": "string"
}
```

## 25. App-operation
This part is about the api for application operation
### 25.1 POST clean env
clean test env
```
Resource URI: /mec/developer/v2/applications/{applicationId}/action/clean-env
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 OK
true
```

### 25.2 GET atp tests
query all atp test
```
Resource URI: /mec/developer/v2/applications/{applicationId}/action/atp-tests
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "appName": "string",
  "status": "string",
  "createTime": "string"
}
```

### 25.3 POST create atp tests
create atp test
```
Resource URI: /mec/developer/v2/applications/{applicationId}/action/atp-tests
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 OK
true
```

### 25.4 POST generate pkg
generate app pkg
```
Resource URI: /mec/developer/v2/applications/{applicationId}/action/generate-package
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "appId": "string",
  "packageFileName": "string",
  "packageFilePath": "string"
}
```

### 25.5 GET one atp test
query one atp test
```
Resource URI: /mec/developer/v2/applications/{applicationId}/atpTests/{atpTestId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|atpTestId|atpTestId|path param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "appName": "string",
  "status": "string",
  "createTime": "string"
}
```

### 25.6 POST release app
release application
```
Resource URI: /mec/developer/v2/applications/{applicationId}/action/release
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|publishAppDto|publishAppDto|body param|yes|

```
publishAppDto
{
  "price": 0,
  "free": false
}
```

**Example response**
```
200 OK
true
```

### 25.7 PUT select host
release app,select host
```
Resource URI: /mec/developer/v2/applications/{applicationId}/action/sel-mephost
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|selectSandbox|selectSandbox|body param|yes|

```
selectSandbox
{
  "mepHostId": "string"
}
```

**Example response**
```
200 OK
true
```

## 26. AppPackage
This part is about the api for application package
### 26.1 GET app package
get app package
```
Resource URI: /mec/developer/v2/apppackages/{packageId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|packageId|packageId|path param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "appId": "string",
  "packageFileName": "string",
  "packageFilePath": "string"
}
```

### 26.2 POST get package content
query package file content
```
Resource URI: /mec/developer/v2/apppackages/{packageId}/action/get-file-content
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|packageId|packageId|path param|yes|
|structureReqDto|structureReqDto|body param|yes|

```
structureReqDto
{
  "filePath": "string"
}
```

**Example response**
```
200 OK
{
  "filePath": "string",
  "content": "string"
}
```

### 26.3 GET package structure
query package structure
```
Resource URI: /mec/developer/v2/apppackages/{packageId}/action/get-pkg-structure
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|packageId|packageId|path param|yes|

**Example response**
```
200 OK
[
  {}
]
```

### 26.4 PUT modify package content
modify package content
```
Resource URI: /mec/developer/v2/apppackages/{packageId}/action/update-file-content
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|packageId|packageId|path param|yes|
|releasedPkgFileContent|releasedPkgFileContent|body param|yes|

```
releasedPkgFileContent
{
  "filePath": "string",
  "content": "string"
}
```

**Example response**
```
200 OK
{
  "filePath": "string",
  "content": "string"
}
```

### 26.5 POST zip package
zip app package
```
Resource URI: /mec/developer/v2/apppackages/{packageId}/action/zip-package
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|atpTestId|atpTestId|path param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "appId": "string",
  "packageFileName": "string",
  "packageFilePath": "string"
}
```

## 27. Helmcharts
This part is about the api for application deploy yaml
### 27.1 GET helm chart
get helm chart
```
Resource URI: /mec/developer/v2/applications/{applicationId}/helmcharts/{helmchartId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|helmchartId|helmchartId|path param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "helmChartFileId": "string",
  "createTime": "2021-12-30T11:08:27.398Z",
  "applicationId": "string",
  "helmChartFileList": [
    {
      "name": "string",
      "innerPath": "string",
      "children": [
        {}
      ],
      "content": "string",
      "file": false
    }
  ]
}
```

### 27.2 DELETE helm chart
delete helm chart
```
Resource URI: /mec/developer/v2/applications/{applicationId}/helmcharts/{helmchartId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|helmchartId|helmchartId|path param|yes|

**Example response**
```
200 OK
true
```

### 27.3 POST download helmchart
download helm package
```
Resource URI: /mec/developer/v2/applications/{applicationId}/helmcharts/{helmchartId}/action/download
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|helmchartId|helmchartId|path param|yes|

**Example response**
```
200 OK
byte[]
```

### 27.4 GET helmchart content
query package content
```
Resource URI: /mec/developer/v2/applications/{applicationId}/helmcharts/{helmchartId}/action/get-inner-file
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|helmchartId|helmchartId|path param|yes|
|filePath|filePath|query param|yes|

**Example response**
```
200 OK
string output
```

### 27.5 GET all helmchart
get all helmcharts
```
Resource URI: /mec/developer/v2/applications/{applicationId}/helmcharts
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|

**Example response**
```
200 OK
[
  {
    "id": "string",
    "name": "string",
    "helmChartFileId": "string",
    "createTime": "2021-12-30T11:08:27.398Z",
    "applicationId": "string",
    "helmChartFileList": [
      {
        "name": "string",
        "innerPath": "string",
        "children": [
          {}
        ],
        "content": "string",
        "file": false
      }
    ]
  }
]
```

### 27.6 POST upload helmchart
upload deploy file
```
Resource URI: /mec/developer/v2/applications/{applicationId}/helmcharts
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|file|file|format param|yes|

**Example response**
```
200 OK
{
  "id": "string",
  "name": "string",
  "helmChartFileId": "string",
  "createTime": "2021-12-30T11:08:27.398Z",
  "applicationId": "string",
  "helmChartFileList": [
    {
      "name": "string",
      "innerPath": "string",
      "children": [
        {}
      ],
      "content": "string",
      "file": false
    }
  ]
}
```

### 27.7 PUT modify helm content
modify helm content
```
Resource URI: /mec/developer/v2/applications/{applicationId}/helmcharts/{helmchartId}/action/modify-inner-file
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|applicationId|applicationId|path param|yes|
|helmchartId|helmchartId|path param|yes|
|content|content|body param|yes|

```
content
{
  "innerFilePath": "string",
  "content": "string"
}
```

**Example response**
```
200 OK
true
```

## 28. ReleasedPackage
This part is about the api for synchronized pkg
### 28.1 GET all released pkg
query all released pkg
```
Resource URI: /mec/developer/v2/released-packages
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|name|name|query param|yes|
|limit|limit|query param|yes|
|offset|limit|query param|yes|

**Example response**
```
200 OK
{}
```

### 28.2 DELETE released pkg
delete released pkg
```
Resource URI: /mec/developer/v2/released-packages/{packageId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|packageId|packageId|path param|yes|

**Example response**
```
200 OK
true
```

### 28.3 POST release pkg
release pkg
```
Resource URI: /mec/developer/v2/released-packages/{packageId}/action/release
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|packageId|packageId|path param|yes|
|publishAppDto|publishAppDto|body param|yes|

```
publishAppDto
{
  "price": 0,
  "free": false
}
```

**Example response**
```
200 OK
true
```

### 28.4 POST get released content
query package content
```
Resource URI: /mec/developer/v2/released-packages/{packageId}/action/get-file-content
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|packageId|packageId|path param|yes|
|structureReqDto|structureReqDto|body param|yes|

```
structureReqDto
{
  "filePath": "string"
}
```

**Example response**
```
200 OK
{
  "filePath": "string",
  "content": "string"
}
```

### 28.5 POST synchronize pkg
synchronize released pkg from appstore
```
Resource URI:/mec/developer/v2/released-packages
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|pkgReqDtos	|pkgReqDtos|body param|yes

```
pkgReqDtos
[
  {
    "appId": "string",
    "packageId": "string"
  }
]
```

**Example response**
```
200 OK
true
```

### 28.6 GET released pkg structure
get released pkg structure
```
Resource URI: /mec/developer/v2/released-packages/{packageId}/action/get-pkg-structure
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|packageId|packageId|path param|yes|

**Example response**
```
200 OK
[
 {}
]
```

### 28.7 PUT modify pkg content
modify released pkg file content
```
Resource URI: /mec/developer/v2/released-packages/{packageId}/action/edit-file-content
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|packageId|packageId|path param|yes|
|releasedPkgFileContent|releasedPkgFileContent|body param|yes|

```
releasedPkgFileContent
{
  "filePath": "string",
  "content": "string"
}
```

**Example response**
```
200 OK
{
  "filePath": "string",
  "content": "string"
}
```

## 29. VmImage
This part is about the api for vm image
### 29.1 GET check upload
check chunk for upload vm image
```
Resource URI: /mec/developer/v2/vmimages/{imageId}/action/upload
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|identifier|identifier|query param|yes|
|imageId|imageId|path param|yes|

**Example response**
```
200 OK
{
  "headers": {
    "string": [
      "string"
    ]
  },
  "body": {},
  "statusCode": "CONTINUE",
  "statusCodeValue": 0
}
```

### 29.2 POST upload vm image
upload vm image
```
Resource URI: /mec/developer/v2/vmimages/{imageId}/action/upload
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|imageId|imageId|path param|yes|
|id|id|query param|yes|
|chunkNumber|chunkNumber|query param|yes|
|chunkSize|chunkSize|query param|yes|
|currentChunkSize|currentChunkSize|query param|yes|
|totalSize|totalSize|query param|yes|
|identifier|identifier|query param|yes|
|filename|filename|query param|yes|
|relativePath|relativePath|query param|yes|
|totalChunks|totalChunks|query param|yes|
|type|type|query param|yes|
|file|file|query param|yes|

**Example response**
```
200 OK
{
  "headers": {
    "string": [
      "string"
    ]
  },
  "body": {},
  "statusCode": "CONTINUE",
  "statusCodeValue": 0
}
```

### 29.3 DELETE cancel upload vm image
cancel upload vm image
```
Resource URI: /mec/developer/v2/vmimages/{imageId}/action/upload
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|imageId|imageId|path param|yes|
|identifier|identifier|query param|yes|

**Example response**
```
200 OK
{
  "headers": {
    "string": [
      "string"
    ]
  },
  "body": {},
  "statusCode": "CONTINUE",
  "statusCodeValue": 0
}
```

### 29.4 POST create vm image
create vm image
```
Resource URI: /mec/developer/v2/vmimages
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|VmImage|VmImage|body param|yes|

```
VmImage
{
  "visibleType": "public",
  "osType": "ubuntu",
  "osVersion": "string",
  "osBitType": "string",
  "systemDiskSize": 0,
  "name": "string"
}
```

**Example response**
```
200 OK
true
```

### 29.5 GET one vm image
query vm image
```
Resource URI: /mec/developer/v2/vmimages/{imageId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|imageId|imageId|path param|yes|

**Example response**
```
200 OK
{
  "id": 0,
  "visibleType": "public",
  "osType": "ubuntu",
  "osVersion": "string",
  "osBitType": "string",
  "systemDiskSize": 0,
  "name": "string",
  "imageFileName": "string",
  "createTime": "string",
  "modifyTime": "string",
  "imageFormat": "string",
  "uploadTime": "string",
  "downLoadUrl": "string",
  "imageSize": 0,
  "status": "UPLOAD_WAIT",
  "imageSlimStatus": "SLIM_WAIT",
  "userId": "string",
  "userName": "string",
  "fileMd5": "string",
  "fileIdentifier": "string",
  "errorType": "string"
}
```

### 29.6 PUT modify vm image
modify vm image
```
Resource URI: /mec/developer/v2/vmimages/{imageId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|imageId|imageId|path param|yes|
|VmImage|VmImage|body param|yes|

```
VmImage
{
  "id": 0,
  "visibleType": "public",
  "osType": "ubuntu",
  "osVersion": "string",
  "osBitType": "string",
  "systemDiskSize": 0,
  "name": "string"
}
```

**Example response**
```
200 OK
true
```

### 29.7 DELETE vm image
delete vm image
```
Resource URI: /mec/developer/v2/vmimages/{imageId}
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|imageId|imageId|path param|yes|

**Example response**
```
200 OK
true
```

### 29.8 GET download vm image
download vm image
```
Resource URI: /mec/developer/v2/vmimages/{imageId}/action/download
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|imageId|imageId|path param|yes|

**Example response**
```
200 OK
binary output.
```

### 29.9 POST get all vm image
query all vm image
```
Resource URI: /mec/developer/v2/vmimages/action/get-list
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|imageId|imageId|path param|yes|
|vmImageReq|vmImageReq|body param|yes|

```
vmImageReq
{
  "name": "string",
  "visibleType": "public",
  "userId": "string",
  "osType": "string",
  "status": "UPLOAD_WAIT",
  "uploadTimeBegin": "string",
  "uploadTimeEnd": "string",
  "queryCtrl": {
    "offset": 0,
    "limit": 0,
    "sortBy": "userName",
    "sortOrder": "ASC"
  }
}
```

**Example response**
```
200 OK
{
  "totalCount": 0,
  "imageList": [
    {
      "id": 0,
      "visibleType": "public",
      "osType": "ubuntu",
      "osVersion": "string",
      "osBitType": "string",
      "systemDiskSize": 0,
      "name": "string",
      "imageFileName": "string",
      "createTime": "string",
      "modifyTime": "string",
      "imageFormat": "string",
      "uploadTime": "string",
      "downLoadUrl": "string",
      "imageSize": 0,
      "status": "UPLOAD_WAIT",
      "imageSlimStatus": "SLIM_WAIT",
      "userId": "string",
      "userName": "string",
      "fileMd5": "string",
      "fileIdentifier": "string",
      "errorType": "string"
    }
  ]
}
```

### 29.10 POST slim vm image
slim vm image
```
Resource URI: /mec/developer/v2/vmimages/{imageId}/action/slim
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|imageId|imageId|path param|yes|

**Example response**
```
200 OK
{
  "operationId": "string"
}
```

### 29.11 GET merge vm image
merge vm image
```
Resource URI: /mec/developer/v2/vmimages/{imageId}/action/merge
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|imageId|imageId|path param|yes|
|fileName|fileName|query param|yes|
|identifier|identifier|query param|yes|

**Example response**
```
200 OK
{
  "headers": {
    "string": [
      "string"
    ]
  },
  "body": {},
  "statusCode": "CONTINUE",
  "statusCodeValue": 0
}
```

### 29.12 PUT publish image
publish image
```
Resource URI: /mec/developer/v2/vmimages/{imageId}/action/publish
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|imageId|imageId|path param|yes|

**Example response**
```
200 OK
true
```

### 29.13 PUT reset image
reset vm image status
```
Resource URI: /mec/developer/v2/vmimages/{imageId}/action/reset
```
|Name|Definition|Type|Required|
|-------------|-------------|------------|------------|
|imageId|imageId|path param|yes|

**Example response**
```
200 OK
true
```