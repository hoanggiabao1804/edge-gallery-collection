pm.test('FE06 login trả authenticate_id', function () {
  pm.response.to.have.status(200);
  const body = pm.response.json();
  pm.expect(body.authenticate_id).to.be.a('string').and.not.empty;
  pm.environment.set('tenantId', body.authenticate_id);
});
