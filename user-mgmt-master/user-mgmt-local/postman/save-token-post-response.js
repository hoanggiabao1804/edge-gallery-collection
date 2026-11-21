pm.test("U02 returns HTTP 200", function () { pm.response.to.have.status(200); });
const body = pm.response.json();
pm.test("User Management returned a JWT and userId", function () {
  pm.expect(body.accessToken).to.be.a("string").and.not.empty;
  pm.expect(body.userId).to.be.a("string").and.not.empty;
});
if (body.accessToken && body.userId) {
  const parts = body.accessToken.split(".");
  pm.test("JWT has three segments", function () { pm.expect(parts).to.have.length(3); });
  const encoded = parts[1].replace(/-/g, "+").replace(/_/g, "/");
  const decoded = typeof atob === "function" ? atob(encoded) : require("buffer").Buffer.from(encoded, "base64").toString("utf8");
  const payload = JSON.parse(decoded);
  pm.test("JWT carries MECM admin role and matching tenant", function () {
    pm.expect(payload.userId).to.eql(body.userId);
    pm.expect(payload.authorities).to.include("ROLE_MECM_ADMIN");
    pm.expect(payload.exp).to.be.above(Math.floor(Date.now() / 1000));
  });
  pm.environment.set("mecmToken", body.accessToken);
  pm.environment.set("tenantId", body.userId);
}
