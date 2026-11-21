// Paste into A02 > Scripts > Pre-request. Auth: No Auth. Body: none.
// Environment variables: gateway, ak, sk. No secrets are logged.
const ak = pm.environment.get("ak");
const sk = pm.environment.get("sk");
if (typeof ak !== "string" || ak.length !== 20 ||
    typeof sk !== "string" || sk.length !== 64) {
    throw new Error("Set environment ak (20 characters) and sk (64 characters).");
}
const url = new URL(pm.variables.replaceIn(pm.request.url.toString()));
if (pm.request.method !== "POST" || url.pathname !== "/mep/token" || url.search) {
    throw new Error("A02 requires POST /mep/token without query parameters.");
}
if (pm.request.body && pm.request.body.mode) {
    throw new Error("Set A02 Body to none; even {} changes the signature.");
}
const host = url.host;
const date = new Date().toISOString().replace(/[:-]|\.\d{3}/g, "");
const encoder = new TextEncoder();
const hex = buffer => Array.from(new Uint8Array(buffer), b => b.toString(16).padStart(2, "0")).join("");
const sha256 = async value => hex(await crypto.subtle.digest("SHA-256", encoder.encode(value)));
const signedHeaders = "content-type;host;x-sdk-date";
const canonicalHeaders = `content-type:application/json\nhost:${host}\nx-sdk-date:${date}\n`;
const canonicalRequest = [
    "POST", "/mep/token/", "", canonicalHeaders, signedHeaders, await sha256("")
].join("\n");
const stringToSign = ["SDK-HMAC-SHA256", date, await sha256(canonicalRequest)].join("\n");
const key = await crypto.subtle.importKey(
    "raw", encoder.encode(sk), {name: "HMAC", hash: "SHA-256"}, false, ["sign"]
);
const signature = hex(await crypto.subtle.sign("HMAC", key, encoder.encode(stringToSign)));
const headers = {
    "Content-Type": "application/json",
    "Host": host,
    "x-sdk-date": date,
    "Authorization": `SDK-HMAC-SHA256 Access=${ak}, SignedHeaders=${signedHeaders}, Signature=${signature}`
};
for (const [name, value] of Object.entries(headers)) {
    pm.request.headers.upsert({key: name, value});
}
