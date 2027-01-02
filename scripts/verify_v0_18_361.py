#!/usr/bin/env python3
"""v0.18.361 (job TEN OF TEN, owner 2027-01-01): Cancel free (keep-waiting, answer stop) is refused when a cancel fee would
apply, and never charges one. Words only; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
y = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 361), c['version']
rule = ('v0.18.361: when a cancel fee would apply (a booked ride inside its fee time), the answer stop is refused with 409 cancel_fee_changed '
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
assert 'v0.18.361 (' in md and 'contract.json#cancelFreeAnyTime.keepWaitingStop' in md
assert 'no fee: no driver accepted); v0.18.361: when a cancel fee would apply' in md
print('v0.18.361 ok')
