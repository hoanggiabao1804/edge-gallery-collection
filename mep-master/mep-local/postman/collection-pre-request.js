// Collection > Scripts > Pre-request. Request names must start with checklist IDs.
// A02 keeps its own request-level signing script. Use No Auth in the collection.
{
    const match = pm.info.requestName.match(/^([APMDEC]\d{2})(?:\b|_)/);
    const id = match && match[1];
    if (id) {
        // For intentional negative cases, set local variable negativeCase=true in
        // the request script. For missing-auth cases also remove Authorization there.
        const need = name => {
            const value = pm.environment.get(name);
            if (value === undefined || value === null || String(value).trim() === "") {
                throw new Error(`${id}: missing environment variable ${name}`);
            }
            return String(value);
        };
        const header = (key, value) => pm.request.headers.upsert({key, value});
        if (id === "M09") pm.environment.set("startedAtMs", Date.now());
        if (/^P/.test(id) && id !== "P01") {
            header("Authorization", `Bearer ${need("token")}`);
        }
        if (["A03", "A04", "A05"].includes(id)) header("X-Real-Ip", "127.0.0.1");
        if (/^M/.test(id) && pm.request.url.toString().includes("{{appId}}")) {
            header("X-AppInstanceId", need("appId"));
        }
        if (id === "C02") header("access_token", need("mecmToken"));
        if (id === "P30") header("callbackReference", need("callbackUrl"));
        if (pm.request.body && pm.request.body.mode === "raw") {
            header("Content-Type", "application/json");
        }
        // ETag handling is opt-in. Preserve manually entered If-Match when off.
        if (String(pm.environment.get("useIfMatch")) === "true") {
            if (id === "P22") header("If-Match", need("dnsEtag"));
            if (id === "P25") header("If-Match", need("trafficEtag"));
        }
        // Fail early on missing placeholders instead of sending literal {{...}}.
        const raw = pm.request.url.toString() + "\n" +
            ((pm.request.body && pm.request.body.raw) || "");
        const unresolved = (pm.variables.replaceIn(raw).match(/\{\{[^{}]+\}\}/g) || [])
            .filter(value => !(id === "A03" && ["{{appId}}", "{{ak}}", "{{sk}}"].includes(value)));
        if (unresolved.length) throw new Error(`${id}: unresolved variables: ${[...new Set(unresolved)].join(", ")}`);
    }
}
