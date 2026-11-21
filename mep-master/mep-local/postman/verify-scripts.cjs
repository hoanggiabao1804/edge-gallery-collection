// Offline checks only: synthetic responses, no network and no real credentials.
// Run: node local/full/postman/verify-scripts.cjs
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
const crypto = require('node:crypto').webcrypto;
const read = name => fs.readFileSync(path.join(__dirname, name), 'utf8');
let checks = 0;
function setup(id, body = {}, code = 200, initial = {}, responseHeaders = {}) {
    const values = {...initial}, local = {}, headers = {}, failures = [];
    function expect(value) {
        let negate = false;
        const chain = new Proxy({}, {get(_, name) {
            if (name === 'not') {negate = !negate; return chain;}
            const check = ok => {assert.ok(negate ? !ok : ok); negate = false; return chain;};
            if (['to','be','and'].includes(name)) return chain;
            if (name === 'empty') return check(value != null && value.length === 0);
            if (name === 'exist') return check(value !== undefined && value !== null);
            if (name === 'a' || name === 'an') return type => check(type === 'array' ? Array.isArray(value) : typeof value === type);
            if (name === 'eql') return other => {assert.deepEqual(value, other); return chain;};
            if (name === 'oneOf') return list => check(list.includes(value));
            throw Error(`Unsupported assertion ${name}`);
        }});
        return chain;
    }
    const pm = {
        info: {requestName: id + ' - fixture'},
        environment: {get: k => values[k], set: (k,v) => values[k]=v, unset: k => delete values[k]},
        variables: {get: k => local[k] ?? values[k], set: (k,v) => local[k]=v,
            replaceIn: s => s.replace(/\{\{(.*?)\}\}/g, (m,k) => local[k] ?? values[k] ?? m)},
        request: {url: {toString: () => 'http://127.0.0.1:18088/'},
            headers: {upsert: ({key,value}) => headers[key]=value}},
        response: {code, json: () => body, headers: {get: k => responseHeaders[k]},
            to: {have: {status: expected => assert.equal(code, expected)}}},
        expect, test: (name,fn) => {try {fn();} catch(e) {failures.push(name + ': ' + e.message);}}
    };
    const run = file => vm.runInNewContext(read(file), {pm, URL, Date, crypto, Uint8Array, TextEncoder});
    return {values, local, headers, failures, pm, run};
}
function test(name, fn) {fn(); checks++; console.log('PASS:', name);}
const post = 'collection-post-response.js', pre = 'collection-pre-request.js';
test('P02 captures service ID and gateway URL', () => {
    const t=setup('P02',{serInstanceId:'svc1',transportInfo:{endpoint:{uris:['http://mep-api-gw.mep:8000/demo']}}},201,{gateway:'http://127.0.0.1:8000'});
    t.run(post); assert.deepEqual(t.failures,[]); assert.equal(t.values.serviceId,'svc1'); assert.equal(t.values.serviceGatewayUrl,'http://127.0.0.1:8000/demo');
});
test('Failed create clears stale service ID', () => {
    const t=setup('P02',{},400,{serviceId:'old'});t.run(post);assert.equal(t.values.serviceId,undefined);assert.equal(t.failures.length,1);
});
test('Subscription Location fallback and isolated IDs', () => {
    const t=setup('P16',{},201,{serviceSubscriptionId:'service-sub'},{Location:'/subscriptions/termination-sub'});
    t.run(post);assert.equal(t.values.terminationSubscriptionId,'termination-sub');assert.equal(t.values.serviceSubscriptionId,'service-sub');
});
test('Task processing is not complete', () => {
    const t=setup('M01',{taskId:'task1',appInstanceId:'app1',configResult:'PROCESSING',configPhase:'0'},200,{appId:'app1'});
    t.run(post);assert.deepEqual(t.failures,[]);assert.equal(t.values.taskDone,'false');assert.equal(t.values.taskId,'task1');
});
test('Task SUCCESS becomes complete', () => {
    const t=setup('M05',{taskId:'task1',appInstanceId:'app1',configResult:'SUCCESS',configPhase:'100'},200,{appId:'app1',taskId:'task1'});
    t.run(post);assert.deepEqual(t.failures,[]);assert.equal(t.values.taskDone,'true');
});
test('Task FAILURE fails even with HTTP 200', () => {
    const t=setup('M05',{taskId:'task1',appInstanceId:'app1',configResult:'FAILURE',Detailed:'DNS error'},200,{appId:'app1',taskId:'task1'});
    t.run(post);assert.equal(t.failures.length,1);assert.equal(t.values.taskDone,'false');assert.equal(t.values.taskDetails,'DNS error');
});
test('Capability selects only registered service', () => {
    const t=setup('M06',[{capabilityId:'other'},{capabilityId:'mine'}],200,{serviceId:'mine'});
    t.run(post);assert.deepEqual(t.failures,[]);assert.equal(t.values.capabilityId,'mine');
});
test('Missing ETag clears stale value; present ETag preserves quotes', () => {
    const t=setup('P21',{},200,{dnsEtag:'old'});t.run(post);assert.equal(t.values.dnsEtag,undefined);
    const u=setup('P22',{},200,{}, {ETag:'"abc"'});u.run(post);assert.equal(u.values.dnsEtag,'"abc"');
});
test('Opt-in If-Match and Bearer headers', () => {
    const t=setup('P22',{},200,{token:'dummy',useIfMatch:'true',dnsEtag:'"abc"'});t.run(pre);
    assert.equal(t.headers['If-Match'],'"abc"');assert.equal(t.headers.Authorization,'Bearer dummy');
});
test('Missing ETag blocks opt-in update', () => {
    const t=setup('P25',{},200,{token:'dummy',useIfMatch:'true'});assert.throws(()=>t.run(pre),/trafficEtag/);
});
test('M09 sets numeric log timestamp', () => {
    const t=setup('M09');t.run(pre);assert.equal(typeof t.values.startedAtMs,'number');
});
test('Negative cases preserve state', () => {
    const t=setup('P02',{},400,{serviceId:'keep'});t.local.negativeCase='true';t.run(post);
    assert.equal(t.values.serviceId,'keep');assert.deepEqual(t.failures,[]);
});
test('Cleanup keeps deleted ID for follow-up, clears token', () => {
    const t=setup('M08',{},200,{serviceId:'deleted',token:'old'});t.run(post);
    assert.equal(t.values.serviceId,'deleted');assert.equal(t.values.token,undefined);
});
test('New app script runs after collection and preserves generated credentials', () => {
    const t=setup('A03');t.pm.request.url.toString=()=> 'http://127.0.0.1:18090/applications/{{appId}}/confs';
    t.pm.request.body={mode:'raw',raw:'{"ak":"{{ak}}","sk":"{{sk}}"}'};
    t.run(pre);t.run('A03-new-test-app-pre-request.js');
    assert.equal(t.values.ak.length,20);assert.equal(t.values.sk.length,64);assert.equal(t.values.appId.length,36);
    const old={...t.values};t.run('A03-new-test-app-pre-request.js');assert.deepEqual(t.values,old);
});
test('Partial credentials are rejected', () => {
    const t=setup('A03',{},200,{ak:'existing'});assert.throws(()=>t.run('A03-new-test-app-pre-request.js'),/Partial/);
});
test('P30 expects 204', () => {const t=setup('P30',{},204);t.run(post);assert.deepEqual(t.failures,[]);});
console.log(`${checks} offline checks passed. No API calls were made.`);
