const password = pm.environment.get("userMgmtAdminPassword");
const csrf = pm.environment.get("userMgmtXsrfToken");
if (!password) throw new Error("Fill userMgmtAdminPassword from user-mgmt-local/.env");
if (!csrf) throw new Error("Run U01 first to obtain XSRF-TOKEN");
pm.request.headers.upsert({key: "X-XSRF-TOKEN", value: csrf});
