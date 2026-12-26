#!/usr/bin/env python3
"""v0.18.312: one payout by its id for the admin (GET /admin/payouts/{payoutId}): read only, the list's row, rights and zones. Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 312), c['version']
p = c['payoutById']
assert p['since'] == '0.18.312' and p['route'] == 'GET /admin/payouts/{payoutId}' and p['permission'] == 'finance.read'
for t in ('one item of GET /admin/payouts', 'no new field'):
    assert t in p['answer'], t
for t in ('404 not_found', 'payout_not_found', "outside the admin's zones", 'the same answer'):
    assert t in p['notFound'], t
P = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))['paths']
assert set(P['/admin/payouts/{payoutId}']) == {'get'}
one, many = P['/admin/payouts/{payoutId}']['get'], P['/admin/payouts']['get']
for k in ('x-permission', 'x-actor', 'security'):
    assert one.get(k) == many.get(k), k
assert one['x-permission'] == p['permission'] and 'requestBody' not in one
assert one['responses']['200']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/Payout'}
assert '404' in one['responses']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.312 (ONE PAYOUT BY ITS ID' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.312 one payout by its id for the admin: ok')
