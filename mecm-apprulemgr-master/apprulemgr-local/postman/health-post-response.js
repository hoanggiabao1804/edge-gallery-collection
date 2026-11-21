pm.test('Health trả 200 và ok', () => {
  pm.response.to.have.status(200);
  pm.expect(pm.response.text().trim()).to.eql('ok');
});
