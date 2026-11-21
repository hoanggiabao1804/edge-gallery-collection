const token = pm.environment.get('appstoreToken');
if (!token) throw new Error('Chạy AF05 để lấy JWT User Management có role APPSTORE_*');
pm.request.headers.upsert({key:'access_token', value:token});
