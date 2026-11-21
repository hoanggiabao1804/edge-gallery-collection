const token = pm.environment.get("mecmToken");
if (!token || !String(token).trim()) {
  throw new Error("Thiếu mecmToken: cần token MECM đúng tenant/role; token MEP Agent không dùng được.");
}
pm.request.headers.upsert({ key: "access_token", value: String(token).trim() });
