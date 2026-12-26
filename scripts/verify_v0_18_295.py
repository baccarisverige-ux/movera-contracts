#!/usr/bin/env python3
"""v0.18.295 (M16): a case carries optional driver { name, car?, plate? }, never a phone number, not on the feed's events.
Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 295), c['version']
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = o['components']['schemas']
d = c['caseDriver']
assert d['since'] == '0.18.295' and d['rule'].startswith('v0.18.295')
for w in ('Incident.driver { name, car?, plate? }', 'GET /admin/incidents', 'drivers.read', 'tripId', 'driverId'):
    assert w in d['rule'], w
assert 'reveal-contacts' in d['noPhone'] and '/admin/incidents/stream' in d['feed']
p = S['IncidentDriver']
assert sorted(p['properties']) == ['car', 'name', 'plate'] and p['required'] == ['name']
assert S['Incident']['properties']['driver']['allOf'][0]['$ref'] == '#/components/schemas/IncidentDriver'
assert 'driver' not in S['Incident']['required']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.295 (THE CASE SAYS THE DRIVER' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.295 the case says the driver, the car and the plate: ok')
