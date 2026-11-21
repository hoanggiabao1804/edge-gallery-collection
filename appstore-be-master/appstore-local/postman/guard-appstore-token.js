const token = String(pm.environment.get('appstoreToken') || '').trim();
if (!token) throw new Error('Thiếu appstoreToken: JWT User Management có role APPSTORE_*');
pm.request.headers.upsert({key: 'access_token', value: token});
