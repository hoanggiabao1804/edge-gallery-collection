// OPTIONAL, A03 request only, in a NEW EMPTY test environment.
// Creates one coherent appId/AK/SK set once. Never overwrites existing credentials.
{
    const names = ["appId", "ak", "sk"];
    const present = names.map(name => Boolean(pm.environment.get(name)));
    if (present.some(Boolean) && !present.every(Boolean)) {
        throw new Error("Partial appId/ak/sk: fill all three from the same app, or clear all three in a NEW test environment.");
    }
    if (!present.some(Boolean)) {
        const randomHex = bytes => Array.from(crypto.getRandomValues(new Uint8Array(bytes)),
            b => b.toString(16).padStart(2, "0")).join("");
        pm.environment.set("appId", crypto.randomUUID());
        pm.environment.set("ak", randomHex(10));
        pm.environment.set("sk", randomHex(32));
    }
}
