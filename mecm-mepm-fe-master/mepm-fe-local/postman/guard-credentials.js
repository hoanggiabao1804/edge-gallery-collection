const user = pm.environment.get('mecmUser');
const tenant = pm.environment.get('tenantId');
if (!user) throw new Error('Thiếu mecmUser: chạy FE06 trước.');
if (!tenant) throw new Error('Thiếu tenantId: chạy FE06 để lấy authenticate_id.');
pm.request.headers.upsert({ key: 'name', value: String(user) });
pm.request.headers.upsert({ key: 'key', value: String(pm.environment.get('mecmKey') || '') });
