const tenantId = String(pm.environment.get('tenantId') || '').trim();
if (!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(tenantId)) {
  throw new Error('tenantId phải là UUID; nếu có MECM token, dùng userId trong token.');
}

const token = String(pm.environment.get('mecmToken') || '').trim();
if (!token) throw new Error('Thiếu mecmToken do MECM User Management cấp; token MEP Agent không dùng được.');
pm.request.headers.upsert({key: 'access_token', value: token});
