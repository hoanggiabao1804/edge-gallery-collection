const token = String(pm.environment.get('mecmToken') || '').trim();
if (!token) throw new Error('Thiếu mecmToken do MECM User Management cấp; token MEP Agent không dùng được.');
pm.request.headers.upsert({key: 'access_token', value: token});
