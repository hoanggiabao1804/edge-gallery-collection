if (pm.response.code >= 200 && pm.response.code < 300) {
  const data = pm.response.json();
  if (data.appId) pm.environment.set('appId', data.appId);
  if (data.packageId) pm.environment.set('packageId', data.packageId);
}
