if (pm.response.code !== 200) throw new Error('User Management không cấp JWT');
const body = pm.response.json();
if (!body.accessToken) throw new Error('Response thiếu accessToken');
const payload = JSON.parse(atob(body.accessToken.split('.')[1].replace(/-/g,'+').replace(/_/g,'/')));
const roles = Array.isArray(payload.authorities) ? payload.authorities : [];
if (!roles.some(role => /^ROLE_APPSTORE_(ADMIN|TENANT|GUEST)$/.test(role))) throw new Error('JWT không có quyền APPSTORE_*');
pm.environment.set('appstoreToken', body.accessToken);
