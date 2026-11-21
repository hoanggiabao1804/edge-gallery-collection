pm.test('AppD GET trả 200', () => pm.response.to.have.status(200));
pm.test('AppD có tên đúng', () => {
  const body = pm.response.json();
  pm.expect(body.appName).to.eql(pm.environment.get('appName'));
  pm.expect(body.appDNSRule).to.be.an('array').that.is.not.empty;
  const expected = Number(pm.environment.get('expectedDnsTtl'));
  if (expected) pm.expect(body.appDNSRule[0].ttl).to.eql(expected);
});
