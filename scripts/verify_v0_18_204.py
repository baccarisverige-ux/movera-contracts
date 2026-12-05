#!/usr/bin/env python3
# v0.18.204 (live pickup ETA on Choose your ride; reviewer plan step 1): GET /rider/pickup-eta, PickupEtaAnswer,
# DispatchDocument.livePickupEta (contract.json#livePickupEta, openapi part 2180). Fails on main, passes here.
import json, re, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= ((0, 18, 204)), 'version 0.18.204 or later'
L = c['livePickupEta']
assert L['since'] == '0.18.204' and L['path'] == 'GET /rider/pickup-eta' and L['sources'] == ['live', 'estimate']
for k in ('note', 'live', 'estimate', 'stale', 'estimator', 'cost', 'cache', 'rateLimit', 'app', 'setting', 'arriveBy', 'privacy', 'fallback', 'admin', 'rider', 'driver', 'server'):
    assert isinstance(L[k], str) and L[k], k
assert L['pollFloorSeconds'] == 5 and L['cacheSeconds'] == 10 and L['perSessionPerMinute'] >= 60 // L['pollFloorSeconds']
assert L['maxOnScreenMinutes'] >= 1
assert 'serverTime' in L['stale'] and 'phone' in L['stale'], 'age from serverTime, never the phone clock'
assert 'no Google' in L['cost'] and 'unchanged' in L['fallback']
st = L['settingRanges']
assert st['pollAfterSeconds'] == {'min': 5, 'max': 60, 'default': 12}
assert st['staleAfterSeconds'] == {'min': 10, 'max': 120, 'default': 30}
assert st['freshFixSeconds'] == {'min': 15, 'max': 120, 'default': 45}
assert c['configDefaults']['livePickupEta'] == {'on': False, 'pollAfterSeconds': 12, 'staleAfterSeconds': 30, 'freshFixSeconds': 45}, 'off by default'
# Review point 1: the app learns the switch from its rider config, never by calling the endpoint.
assert 'features.livePickupEta' in L['riderConfig'] and 'does not call' in L['setting']
# Review point 2: live only on a fresh fix; measuredAt = the computation time.
assert 'freshFixSeconds' in L['live'] and 'computation' in L['live'] and 'exact pickup point' in L['cache']
for k in ('freshFix', 'outsideZone'):
    assert isinstance(L[k], str) and L[k], k
spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']
# The path: rider only, read-only, lat/lng required, 429 with Retry-After.
op = spec['paths']['/rider/pickup-eta']['get']
assert op['x-actor'] == ['rider'] and op.get('x-read-only') is True
names = {p.get('name'): p for p in op['parameters'] if 'name' in p}
assert names['lat']['required'] and names['lng']['required']
assert op['responses']['200']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/PickupEtaAnswer'}
assert op['responses']['429'] == {'$ref': '#/components/responses/RateLimited'}
assert 'Retry-After' in spec['components']['responses']['RateLimited']['headers']
# The setting.
d = S['DispatchDocument']['properties']['livePickupEta']
assert d['additionalProperties'] is False and d['required'] == ['on']
for k, r in st.items():
    p = d['properties'][k]
    assert (p['minimum'], p['maximum'], p['default']) == (r['min'], r['max'], r['default']), k
assert d['properties']['on']['default'] is False
assert spec['components']['schemas']['RiderAppConfig']['properties']['features']['properties']['livePickupEta']['type'] == 'boolean'
# The quote schema is unchanged by this version (the quote's ETA stays the fallback).
q = S['Quote']
assert 'pickupEtaSeconds' in q['properties'] and not any(k.startswith('live') for k in q['properties'])
assert 'v0.18.204' not in json.dumps(q)
# No driver id and no coordinates anywhere in the answer (statement checked on the schema).
banned = re.compile(r'(?i)(driver|vehicle|plate|lat|lng|lon|position|coord|point|heading)')
def walk(sc, seen=()):
    if '$ref' in sc:
        n = sc['$ref'].split('/')[-1]
        if n in seen or n == 'Timestamp': return
        return walk(S[n], seen + (n,))
    for k in ('oneOf', 'anyOf', 'allOf'):
        for x in sc.get(k, []): walk(x, seen)
    if 'items' in sc: walk(sc['items'], seen)
    if sc.get('type') == 'object':
        assert sc.get('additionalProperties') is False, 'closed object'
        for pn, pv in sc.get('properties', {}).items():
            assert not banned.search(pn), 'no driver id / coordinates: ' + pn
            walk(pv, seen)
walk({'$ref': '#/components/schemas/PickupEtaAnswer'})
assert 'no driver id' in L['privacy'] and 'no coordinates' in L['privacy']
# Fixtures against the schema (a small validator for the keywords these schemas use; CI has no jsonschema).
TYPES = {'object': dict, 'array': list, 'string': str, 'null': type(None)}
def ok(v, sc):
    if '$ref' in sc: return ok(v, S[sc['$ref'].split('/')[-1]])
    if 'oneOf' in sc: return sum(ok(v, x) for x in sc['oneOf']) == 1
    t = sc.get('type')
    if t == 'integer' and (isinstance(v, bool) or not isinstance(v, int)): return False
    if t == 'number' and (isinstance(v, bool) or not isinstance(v, (int, float))): return False
    if t in TYPES and not isinstance(v, TYPES[t]): return False
    if 'enum' in sc and v not in sc['enum']: return False
    if 'minimum' in sc and v < sc['minimum']: return False
    if 'maximum' in sc and v > sc['maximum']: return False
    if 'pattern' in sc and not re.search(sc['pattern'], v): return False
    if t == 'array': return all(ok(x, sc['items']) for x in v)
    if t == 'object':
        pr = sc.get('properties', {})
        if any(k not in v for k in sc.get('required', [])): return False
        if sc.get('additionalProperties') is False and any(k not in pr for k in v): return False
        return all(ok(x, pr[k]) for k, x in v.items() if k in pr)
    return True
ANSWER = {'$ref': '#/components/schemas/PickupEtaAnswer'}
fx = json.load(open('fixtures/live_pickup_eta.json'))
for a in fx['valid']:
    assert ok(a, ANSWER), 'valid answer rejected'
for r in fx['rejected']:
    assert not ok(r['answer'], ANSWER), 'should be rejected: ' + r['why']
assert len(fx['rejected']) >= 9
assert fx['refusal']['status'] == 429 and int(fx['refusal']['headers']['Retry-After']) >= 0 and fx['refusal']['body']['code'] == 'rate_limited'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.204 (live pickup ETA' in md + open('CHANGELOG.md', encoding='utf-8').read()
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.204 ok')
