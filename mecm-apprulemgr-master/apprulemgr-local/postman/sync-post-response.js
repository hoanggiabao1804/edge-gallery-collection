pm.test('Đồng bộ trả HTTP 200 và JSON', () => {
  pm.response.to.have.status(200);
  pm.response.json();
});
