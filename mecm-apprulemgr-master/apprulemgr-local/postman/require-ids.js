const tenantId = String(pm.environment.get('tenantId') || '').trim();
const appInstanceId = String(pm.environment.get('appInstanceId') || '').trim();
const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
if (!uuid.test(tenantId)) throw new Error('tenantId phải là UUID; nếu có MECM token, dùng userId trong token.');
if (!uuid.test(appInstanceId)) throw new Error('appInstanceId phải là UUID của AppD trên MEP.');

if (!pm.environment.get('appName')) pm.environment.set('appName', 'apprule-' + appInstanceId.slice(0, 8));

const token = String(pm.environment.get('mecmToken') || '').trim();
if (!token) throw new Error('Thiếu mecmToken do MECM User Management cấp; token MEP Agent không dùng được.');
pm.request.headers.upsert({key: 'access_token', value: token});
