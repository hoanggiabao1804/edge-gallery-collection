pm.test('FE10 trả danh sách service MEP', function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.retCode).to.eql(0);
  const first = (body.data || []).find(s => s._links && s._links.appInstanceId);
  if (first) pm.environment.set('appInstanceId', first._links.appInstanceId);
});
