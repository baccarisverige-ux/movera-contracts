#!/usr/bin/env python3
# v0.18.208 (map cars on roads; source movera-server docs/contract-notes/map-cars-roads.md, server PR #385): the nearby item
# { key, lat, lng, heading?, trail? } (trail = encoded polyline, precision 5, 2-12 points, ending at the shown point),
# NearbyVehicleList.road { hopFadeMeters, attribution }, riderNearby.road, CountryRules.mapCars (defaults and ranges of the
# note), configDocs.keptKeys.country_rules += mapCars, GET/PUT /admin/maps/cars-on-roads?country=XX, the 429 and
# empty-list rules (contract.json#mapCars, fixtures/map_cars.json, openapi part 2200). Fails on main, passes here.
import json, re, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 208), 'version 0.18.208 or later'
M = c['mapCars']
assert M['since'] == '0.18.208' and M['path'] == 'GET /rider/nearby-vehicles' and M['sweepCellMeters'] == 500
for k in ('note', 'item', 'road', 'noRoadFile', 'limits', 'sweep', 'outsideZone', 'emptyList', 'badPoint', 'headers', 'settings', 'validation', 'kept', 'privacy', 'storage', 'cost'):
    assert isinstance(M[k], str) and M[k], k
assert M['trail'] == {'encoding': 'polyline', 'precision': 5, 'minPoints': 2, 'maxPoints': 12, 'endsAtShownPoint': True}

# riderNearby.road exactly as the note, section 3.
RR = c['riderNearby']['road']
assert {k: v for k, v in RR.items() if k != 'note'} == {'enabled': True, 'snapMaxMeters': 40, 'trailMeters': 120, 'trailMaxPoints': 12,
                                                       'roundDecimals': 5, 'hopFadeMeters': 250, 'attribution': '© OpenStreetMap contributors'}
assert c['riderNearby']['roundDecimals'] == 4 and c['riderNearby']['radiusMeters'] == 3000, 'unchanged keys'
assert 'drives off' in c['driverHome']['nearbyBlur']['road'] and c['driverHome']['nearbyBlur']['note'].startswith('G3-D4'), 'nearbyBlur note kept'

# CountryRules.mapCars: defaults and ranges exactly as the note, section 4.
R = M['settingRanges']
NOTE = {  # field: (default, min, max)
    'googleDailyCap': (0, 0, 10000), 'googleMonthlyCap': (0, 0, 100000), 'snapMaxMeters': (40, 20, 80), 'trailMeters': (120, 0, 300),
    'standRadiusMeters': (25, 10, 30), 'standAfterSeconds': (90, 30, 600), 'sparseMinCars': (3, 0, 20),
    'sparseWalkMinMeters': (200, 100, 1000), 'sparseWalkMaxMeters': (400, 100, 1000), 'hideStandingAfterMinutes': (30, 0, 1440),
    'delayMaxSeconds': (20, 0, 60), 'midnightGapMinMinutes': (5, 0, 120), 'midnightGapMaxMinutes': (20, 0, 120),
    'perSessionPerMinute': (30, 0, 600), 'perAddressPerMinute': (600, 0, 6000), 'cellsPerMinute': (6, 0, 600), 'cellsPerHour': (40, 0, 6000),
    'newAccountCellsPerMinute': (3, 0, 600), 'newAccountCellsPerHour': (15, 0, 6000), 'newAccountHours': (24, 0, 720),
}
for k, (d, lo, hi) in NOTE.items():
    assert (R[k]['default'], R[k]['min'], R[k]['max']) == (d, lo, hi), k
assert R['enabled'] == {'type': 'boolean', 'default': True}
assert R['engines'] == {'type': 'list', 'of': ['osm', 'google'], 'unique': True, 'default': ['osm']}, 'Google off by default'
assert R['junctionMode'] == {'enum': ['straightest', 'seeded'], 'default': 'straightest'} and R['whenNoRoad'] == {'enum': ['hide', 'blur'], 'default': 'hide'}
assert set(R) == set(NOTE) | {'enabled', 'engines', 'junctionMode', 'whenNoRoad'} and len(R) == 24
assert c['configDefaults']['mapCars'] == {k: v['default'] for k, v in R.items()}
assert c['configDocs']['keptKeys']['country_rules'][-1] == 'mapCars', 'mapCars is a kept key'
assert 'invalid_map_cars' in c['errors']['reason'] and 'country_rules_not_published' in c['errors']['reason']

# openapi.
spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']
NV = S['NearbyVehicle']
assert set(NV['properties']) == {'key', 'lat', 'lng', 'heading', 'trail'} and NV['additionalProperties'] is False and NV['required'] == ['key', 'lat', 'lng']
NL = S['NearbyVehicleList']
assert NL['properties']['road']['required'] == ['hopFadeMeters', 'attribution'] and 'road' not in NL['required']
assert S['CountryRules']['properties']['mapCars'] == {'$ref': '#/components/schemas/MapCarsSettings'} and 'mapCars' not in S['CountryRules']['required']
MS = S['MapCarsSettings']
assert MS['additionalProperties'] is False and not MS.get('required') and set(MS['properties']) == set(R)
for k, (d, lo, hi) in NOTE.items():
    p = MS['properties'][k]
    assert (p['type'], p['default'], p['minimum'], p['maximum']) == ('integer', d, lo, hi), k
nb = spec['paths']['/rider/nearby-vehicles']['get']
assert nb['responses']['429'] == {'$ref': '#/components/responses/RateLimited'} and 'too_many_requests' in nb['description']
assert 'items []' in nb['description'] and nb['responses']['200']['headers']['Cache-Control']['schema']['enum'] == ['private, no-store']
ad = spec['paths']['/admin/maps/cars-on-roads']
assert ad['get']['x-permission'] == 'settings.read' and ad['put']['x-permission'] == 'settings.publish'
for m in ('get', 'put'):
    ps = [p for p in ad[m]['parameters'] if p.get('name') == 'country']
    assert len(ps) == 1 and ps[0]['required'] is True, m
    assert ad[m]['responses']['200']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/MapCarsStatus'}
assert ad['put']['requestBody']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/MapCarsSettings'} and '409' in ad['put']['responses']
assert 'invalid_map_cars' in ad['put']['description'] and 'country_rules_not_published' in ad['put']['description']
# Never a position in the admin answer.
def walk(sc, seen=()):
    if '$ref' in sc:
        n = sc['$ref'].split('/')[-1]
        if n in seen: return
        return walk(S[n], seen + (n,))
    for x in sc.get('oneOf', []) + ([sc['items']] if 'items' in sc else []): walk(x, seen)
    for pn, pv in sc.get('properties', {}).items():
        assert not re.fullmatch(r'lat|lng|latitude|longitude|position|location|driverId', pn), 'no position: ' + pn
        walk(pv, seen)
walk({'$ref': '#/components/schemas/MapCarsStatus'})

# Fixtures (a small validator for the keywords these schemas use; CI has no jsonschema).
TYPES = {'object': dict, 'array': list, 'string': str, 'boolean': bool, 'null': type(None)}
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
    if 'minLength' in sc and len(v) < sc['minLength']: return False
    if 'maxLength' in sc and len(v) > sc['maxLength']: return False
    if 'pattern' in sc and not re.search(sc['pattern'], v): return False
    if t == 'array':
        if 'maxItems' in sc and len(v) > sc['maxItems']: return False
        if sc.get('uniqueItems') and len(set(map(json.dumps, v))) != len(v): return False
        return all(ok(x, sc['items']) for x in v)
    if t == 'object':
        pr = sc.get('properties', {})
        if any(k not in v for k in sc.get('required', [])): return False
        if sc.get('additionalProperties') is False and any(k not in pr for k in v): return False
        return all(ok(x, pr[k]) for k, x in v.items() if k in pr)
    return True
def decode(poly):
    pts, i, la, ln = [], 0, 0, 0
    while i < len(poly):
        vals = []
        for _ in (0, 1):
            sh = res = 0
            while True:
                ch = ord(poly[i]) - 63; i += 1
                res |= (ch & 0x1f) << sh; sh += 5
                if ch < 0x20: break
            vals.append(~(res >> 1) if res & 1 else res >> 1)
        la += vals[0]; ln += vals[1]
        pts.append((la / 1e5, ln / 1e5))
    return pts
def trail_ok(item):
    if 'trail' not in item: return True
    try: pts = decode(item['trail'])
    except (IndexError, ValueError): return False
    return M['trail']['minPoints'] <= len(pts) <= M['trail']['maxPoints'] and pts[-1] == (round(item['lat'], 5), round(item['lng'], 5))
def answer_ok(a):
    return ok(a, {'$ref': '#/components/schemas/NearbyVehicleList'}) and all(trail_ok(x) for x in a['items'])
def settings_ok(body):
    if not ok(body, {'$ref': '#/components/schemas/MapCarsSettings'}): return False
    v = {**c['configDefaults']['mapCars'], **body}
    return v['sparseWalkMaxMeters'] > v['sparseWalkMinMeters'] and v['midnightGapMaxMinutes'] >= v['midnightGapMinMinutes']
def read(stored):
    out = {}
    for k, d in c['configDefaults']['mapCars'].items():
        v = (stored or {}).get(k, d)
        out[k] = v if ok(v, MS['properties'][k]) else d
    return out
fx = json.load(open('fixtures/map_cars.json'))
for a in fx['answers']['valid']:
    assert answer_ok(a), 'valid answer rejected'
for r in fx['answers']['rejected']:
    assert not answer_ok(r['answer']), 'should be rejected: ' + r['why']
assert any('trail' in x for a in fx['answers']['valid'] for x in a['items']) and any(a['items'] == [] for a in fx['answers']['valid'])
for b in fx['settings']['valid']:
    assert settings_ok(b), 'valid settings rejected: %r' % (b,)
for r in fx['settings']['rejected']:
    assert not settings_ok(r['body']), 'should be rejected: ' + r['why']
for r in fx['reads']:
    got = read(r['stored'])
    assert all(got[k] == v for k, v in r['reads'].items()), r
rf = fx['refusal']
assert rf['status'] == 429 and int(rf['headers']['Retry-After']) >= 0 and rf['body'] == {'code': 'rate_limited', 'reason': 'too_many_requests'}
for e in fx['empty']:
    assert e['status'] == 200 and e['body']['items'] == [] and answer_ok(e['body']), e['why']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.208 (map cars on roads' in md + open('CHANGELOG.md', encoding='utf-8').read()
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('verify_v0_18_208: map cars on roads ok')
# Server note @616c01d: Restore / Undo last publish of country_rules keeps the live mapCars.
assert 'v0.18.208 (mapCars.restore): CountryRules.mapCars' in c['pricingHistory']['restoreKeeps'] and 'pricingHistory.restoreKeeps' in M['restore']
assert 'Restore keeps mapCars' in spec['paths']['/admin/config/{doc}/restore']['post']['description']
print('verify_v0_18_208: restore keeps mapCars ok')
