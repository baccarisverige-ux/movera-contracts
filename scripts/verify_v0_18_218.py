#!/usr/bin/env python3
# v0.18.218 (old position of a still phone; owner "A: stay visible up to 30 min"): GeoFix.resentAt (optional),
# CountryRules.staleFixMaxMinutes (5-60, default 20; owner changed 30 to 20), LiveDriver.oldPosition / positionAgeSeconds, the rule and its
# cases (contract.json#staleFix, fixtures/stale_fix.json, openapi part 2210). Fails on main, passes here.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 218), 'version 0.18.218 or later'
F = c['staleFix']
assert F['since'] == '0.18.218' and F['defaultMinutes'] == 20 and F['rangeMinutes'] == [5, 60]
assert F['freshSeconds'] == 300 and F['receivedWithinSeconds'] == c['liveDrivers']['staleAfterSeconds'] == 120
assert F['resentAheadSeconds'] == 60 and F['resentMaxAgeSeconds'] == 600
for k in ('note', 'field', 'rule', 'moving', 'backwardCompatible', 'setting', 'server', 'unchanged', 'admin', 'driverApp', 'riderApp'):
    assert isinstance(F[k], str) and F[k], k
assert len(F['where']) == 4 and c['configDefaults']['staleFixMaxMinutes'] == 20
assert 'staleFixMaxMinutes' not in c['configDocs']['keptKeys']['country_rules'], 'owned by the admin country rules screen, not a kept key'

# The cases agree with the rule (a reference implementation of contract.json#staleFix.rule).
fx = json.load(open(F['cases']))
assert fx['freshSeconds'] == F['freshSeconds'] and fx['receivedWithinSeconds'] == F['receivedWithinSeconds']
def counts(k):
    if k['measuredAgeSeconds'] < fx['freshSeconds']:
        return True
    return k['resent'] and not k['moving'] and k['receivedAgeSeconds'] < fx['receivedWithinSeconds'] and k['measuredAgeSeconds'] < k['staleFixMaxMinutes'] * 60
assert len(fx['cases']) >= 10
for k in fx['cases']:
    assert F['rangeMinutes'][0] <= k['staleFixMaxMinutes'] <= F['rangeMinutes'][1], k['name']
    assert counts(k) is k['counts'], k['name']
assert any(k['counts'] and k['resent'] and k['measuredAgeSeconds'] >= 300 for k in fx['cases']), 'a re-sent old position that counts'
assert any(not k['counts'] and not k['resent'] and k['measuredAgeSeconds'] >= 300 for k in fx['cases']), 'an old app keeps the 300 s rule'
assert any(not k['counts'] and k['resent'] and k['moving'] for k in fx['cases']), 'a moving driver keeps the 300 s rule'

# openapi.
spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']
G = S['GeoFix']
assert G['properties']['resentAt']['format'] == 'date-time' and 'resentAt' not in G['required'], 'resentAt is optional'
assert G['required'] == ['lat', 'lng', 'accuracy', 'measuredAt'], 'the required fields of a fix are unchanged'
p = S['CountryRules']['properties']['staleFixMaxMinutes']
assert (p['type'], p['minimum'], p['maximum'], p['default']) == ('integer', 5, 60, 20) and 'staleFixMaxMinutes' not in S['CountryRules']['required']
L = S['LiveDriver']
assert L['properties']['oldPosition']['type'] == 'boolean' and L['properties']['positionAgeSeconds'] == {**L['properties']['positionAgeSeconds'], 'type': 'integer', 'minimum': 0}
assert 'oldPosition' not in L['required'] and 'positionAgeSeconds' not in L['required']
assert 'resentAt' in spec['paths']['/driver/location']['post']['description']
assert 'staleFixMaxMinutes' in spec['paths']['/rider/nearby-vehicles']['get']['description']
assert 'oldPosition' in spec['paths']['/admin/live/drivers']['get']['description']

md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.218 (old position of a still phone' in md + ch
assert '\nv0.18.203 (Sentry fix-forward' not in md and '\nv0.18.203 (Sentry fix-forward' in ch, 'the v0.18.203 note moved word for word'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.218 ok')
