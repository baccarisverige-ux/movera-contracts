#!/usr/bin/env python3
"""v0.18.318: every signed-in admin reads the names of their own zones (GET /admin/zones/names): id, names and country, no other field. Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 318), c['version']
z = c['zones']['ownNames']
assert z['since'] == '0.18.318' and z['route'] == 'GET /admin/zones/names'
assert z['fields'] == ['zoneId', 'names', 'country']
for t in ('Every signed-in admin', 'zones.read is not needed'):
    assert t in z['who'], t
for t in ('open and closed', 'No other zone'):
    assert t in z['which'], t
spec = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
P, S = spec['paths'], spec['components']['schemas']
assert set(P['/admin/zones/names']) == {'get'}
one = P['/admin/zones/names']['get']
assert one['x-actor'] == ['admin'] and 'x-permission' not in one and 'requestBody' not in one
assert one.get('security') == P['/admin/zones']['get'].get('security')
assert one['responses']['200']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/ZoneNameList'}
assert S['ZoneNameList']['properties']['zones']['items'] == {'$ref': '#/components/schemas/ZoneNameEntry'}
entry = S['ZoneNameEntry']
assert list(entry['properties']) == z['fields'] and entry['required'] == z['fields'] and entry['additionalProperties'] is False
# The zone itself keeps its permission.
assert P['/admin/zones']['get']['x-permission'] == 'zones.read'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.318 (NAMES OF OWN ZONES' in md + open('CHANGELOG.md', encoding='utf-8').read()
assert '`GET /admin/zones/names`' in md
print('v0.18.318 names of own zones for every admin: ok')
