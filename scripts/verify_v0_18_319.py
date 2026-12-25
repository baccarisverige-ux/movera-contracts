#!/usr/bin/env python3
"""v0.18.319: a request that waits for a second admin says whether the driver gets the money or loses it
(Approval.moneyDirection). Additive; the amount stays without a sign; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 319), c['version']
d = c['adminApproval']['moneyDirection']
assert d['since'] == '0.18.319' and d['rule'].startswith('v0.18.319') and 'without a sign' in d['rule']
assert d['values'] == ['added', 'taken']
assert list(d['actions']) == ['money.payout_adjustment', 'money.driver_pay', 'trip.adjust']
assert 'already waiting' in d['older'] and 'never guessed' in d['unknown'] and 'older server' in d['panel']
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
A = o['components']['schemas']['Approval']
assert A['properties']['moneyDirection']['enum'] == d['values'] and 'moneyDirection' not in A['required'], 'optional'
assert {'amount', 'reasonCode', 'run'} <= set(A['properties'])
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.319 (APPROVAL DIRECTION' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.319 the direction of a waiting money request: ok')
