// Paste into A02 > Scripts > Post-response.
// Clear any old token so a failed refresh cannot silently reuse it.
pm.environment.unset("token");
pm.test("A02 returns an access token", function () {
    pm.response.to.have.status(200);
    const body = pm.response.json();
    pm.expect(body.access_token).to.be.a("string").and.not.empty;
    pm.environment.set("token", body.access_token);
});
