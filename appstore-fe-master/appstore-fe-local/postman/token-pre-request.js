const csrf = pm.environment.get('appstoreXsrfToken');
const user = pm.environment.get('appstoreUsername');
const password = pm.environment.get('appstorePassword');
if (!csrf) throw new Error('Chạy AF04 trước để lấy XSRF-TOKEN');
if (!user || !password) throw new Error('Điền appstoreUsername và appstorePassword');
pm.request.headers.upsert({key:'X-XSRF-TOKEN', value: csrf});
