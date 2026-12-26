#!/usr/bin/env python3
"""v0.18.294 (W1-18): GET /admin/audit rows carry optional AuditEntry.zoneId. Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 294), c['version']
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = o['components']['schemas']
z = c['auditZone']
assert z['since'] == '0.18.294' and z['rule'].startswith('v0.18.294')
for w in ('GET /admin/audit', 'AuditEntry.zoneId', 'absent', 'never null'):
    assert w in z['rule'], w
a = S['AuditEntry']
assert a['properties']['zoneId']['allOf'][0]['$ref'] == '#/components/schemas/Id' and 'zoneId' not in a['required']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.294 (AUDIT ROWS SAY THEIR ZONE' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.294 audit rows say their zone: ok')
