#!/usr/bin/env python3
"""v0.18.332: a payout above 0 leaves to a driver only while his bank is approved (contract.json#driverBankDetails.approvedBank);
one new reason value, bank_not_approved. The number also holds v0.18.321 and v0.18.301. Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 332), c['version']
d = c['driverBankDetails']
a = d['approvedBank']
assert a['since'] == d['since'] == '0.18.332' and 'only while his bank is approved' in a['rule']
for t in ('409 conflict, reason bank_not_approved', 'nothing is written', 'confirmBankHold does not pass it'):
    assert t in a['markPaidByHand'], t
for t in ('no new claim', 'no release of a held share', 'never sent again'):
    assert t in a['cardJob'], t
for t in ('0 or less', 'paid to that company outside Movera'):
    assert t in a['open'], t
assert a['zones'].startswith('OPEN (owner)') and 'approvedBank' in d['paysNothing']
y = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert 'bank_not_approved' in y['paths']['/admin/payouts/{payoutId}/paid']['post']['description']
m = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.332 (' in m and 'bank_not_approved' in m
print('v0.18.332 money leaves to a driver only while his bank is approved: ok')
