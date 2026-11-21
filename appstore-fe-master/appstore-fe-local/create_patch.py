#!/usr/bin/env python3
"""Regenerate build-time patch from pristine AppStore FE source."""
from pathlib import Path
from difflib import unified_diff
import re
root=Path(__file__).resolve().parent.parent
changes={}

p='src/main.js'
s=(root/p).read_text()
s2=s.replace("import Vue from 'vue'", "import Vue from 'vue'\nimport axios from 'axios'")
s2=s2.replace("new Vue({", "// Local gateway uses a real User Management JWT in the AppStore header.\naxios.defaults.headers.common['access_token'] = sessionStorage.getItem('accessToken') || ''\nnew Vue({")
assert s2!=s
changes[p]=(s,s2)

p='src/tools/api.js'
s=(root/p).read_text()
start=s.index('function getUserInfo () {')
end=s.index('\nlet myAppStore = {',start)
replacement='''function getUserInfo () {
  const token = sessionStorage.getItem('accessToken')
  if (!token) {
    window.location.href = '/local-login.html'
    return Promise.reject(new Error('AppStore token is missing'))
  }
  try {
    const part = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
    const claims = JSON.parse(atob(part.padEnd(Math.ceil(part.length / 4) * 4, '=')))
    if (!claims.exp || claims.exp * 1000 <= Date.now()) {
      sessionStorage.removeItem('accessToken')
      window.location.href = '/local-login.html'
      return Promise.reject(new Error('AppStore token expired'))
    }
    const authorities = Array.isArray(claims.authorities)
      ? claims.authorities : String(claims.authorities || '').split(',')
    return Promise.resolve({ data: {
      userId: claims.userId,
      userName: claims.userName,
      accessToken: token,
      authorities: authorities,
      loginPage: '/local-login.html?from=appstore',
      userCenterPage: 'http://127.0.0.1:38068/#/',
      sessId: '',
      forceModifyPwPage: ''
    } })
  } catch (error) {
    sessionStorage.removeItem('accessToken')
    window.location.href = '/local-login.html'
    return Promise.reject(error)
  }
}

function logoutApi () {
  sessionStorage.removeItem('accessToken')
  return Promise.resolve()
}
'''
s2=s[:start]+replacement+s[end:]
assert s2!=s
changes[p]=(s,s2)

p='src/components/layout/Nav.vue'
s=(root/p).read_text()
needle="    startHttpSessionInvalidListener (sessId) {\n      if (typeof (WebSocket) === 'undefined') {"
replacement="    startHttpSessionInvalidListener (sessId) {\n      if (!sessId || typeof (WebSocket) === 'undefined') {"
assert needle in s
s2=s.replace(needle,replacement)
changes[p]=(s,s2)

p='public/index.html'
s=(root/p).read_text()
s2=re.sub(r"\n  <script type='text/javascript'>.*?</script>\n",'\n',s,flags=re.S)
assert s2!=s
changes[p]=(s,s2)

patch=[]
for path,(old,new) in changes.items():
    patch.extend(unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),fromfile='a/'+path,tofile='b/'+path))
(root/'appstore-fe-local/patches/local-integration.patch').write_text(''.join(patch))
print('patched files:', ', '.join(changes))
