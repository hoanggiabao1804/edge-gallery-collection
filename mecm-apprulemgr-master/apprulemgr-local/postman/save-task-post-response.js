let body;
try { body = pm.response.json(); } catch (_) { body = null; }
if (body && body.taskId) pm.environment.set('appRuleTaskId', String(body.taskId));
if (body && body.appInstanceId) pm.environment.set('appInstanceId', String(body.appInstanceId));
if (pm.response.code === 200 && body && body.configResult === 'SUCCESS') {
  if (pm.request.method === 'POST') pm.environment.set('expectedDnsTtl', '30');
  if (pm.request.method === 'PUT') pm.environment.set('expectedDnsTtl', '60');
}
pm.test('AppRule Mgr trả HTTP 200', () => pm.response.to.have.status(200));
pm.test('Kết quả AppD không thất bại', () => {
  pm.expect(body, 'Response phải là JSON').to.be.an('object');
  pm.expect(body.configResult, 'configResult').to.eql('SUCCESS');
});
