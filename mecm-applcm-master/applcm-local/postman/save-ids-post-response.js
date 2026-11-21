// Tùy chọn cho request tạo/query thật. Không ghi đè biến bằng giá trị rỗng.
let body;
try { body = pm.response.json(); } catch (e) { body = null; }
const data = body && (body.data || body);
if (data && typeof data === "object") {
  for (const [field, variable] of [
    ["packageId", "packageId"],
    ["appInstanceId", "appInstanceId"],
    ["hostIp", "hostIp"]
  ]) {
    if (typeof data[field] === "string" && data[field]) {
      pm.environment.set(variable, data[field]);
    }
  }
}
