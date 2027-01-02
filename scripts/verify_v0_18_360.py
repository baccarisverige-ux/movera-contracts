#!/usr/bin/env python3
"""v0.18.360 (job TEN OF TEN, owner 2027-01-01): Cancel free (keep-waiting, answer stop) is refused when a cancel fee would
apply, and never charges one. Words only; X-Api-Version 0.5."""
import json, re, yaml
c = json.load(open('contract.json', encoding='utf-8'))
y = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 360), c['version']
rule = ('v0.18.360: when a cancel fee would apply (a booked ride inside its fee time), the answer stop is refused with 409 cancel_fee_changed '
        'and the rider cancels through POST /trips/{tripId}/cancel, which shows the fee; nothing is cancelled or charged.')
stop = c['cancelFreeAnyTime']['keepWaitingStop']
assert rule in stop and rule in c['noDriverNearby']['riderAnswer']
assert any(rule.rstrip('.') in r for r in c['dispatch']['rules']), 'the search rules say it too'
assert 'never an error toast; not for cancel_fee_changed: there the app asks with the fee first.' in stop
assert 'cancel_fee_changed' in c['errors']['reason'], 'the existing reason'
post = y['paths']['/trips/{tripId}/keep-waiting']['post']
assert post['description'].count(rule) == 2 and '409' in post['responses']
assert set(y['components']['schemas']['KeepWaitingCommand']['properties']) == {'expectedVersion', 'answer'}, 'no new field'
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.360 (' in md and 'contract.json#cancelFreeAnyTime.keepWaitingStop' in md
assert 'no fee: no driver accepted); v0.18.360: when a cancel fee would apply' in md
# What settle speaks for: every road named takes the key, and the three null roads have a GET to read again.
K = c['settleRequestKey']
named = re.findall(r'(DELETE|PATCH|POST|PUT) (/admin/[^,. ]+)', K['onlyFor'])
assert len(named) == 14 and K['neverRan'].endswith('(onlyFor).') and K['ran'].endswith('(answerNull).')
takes = lambda op: any(p.get('$ref', '').endswith('/IdempotencyKey') for p in op['parameters'])
assert all(takes(y['paths'][p][m.lower()]) for m, p in named)
nulls = re.findall(r'PUT (/admin/[^,. ]+)', K['answerNull'])
assert len(nulls) == 3 and all('get' in y['paths'][p] and takes(y['paths'][p]['put']) and ('PUT', p) not in named for p in nulls)
d = y['paths']['/admin/request-keys/settle']['post']['description']
assert K['onlyFor'] in d and K['answerNull'] in d
print('v0.18.360 ok')
