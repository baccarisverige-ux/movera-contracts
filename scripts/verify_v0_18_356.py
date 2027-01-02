#!/usr/bin/env python3
"""v0.18.356 (job TEN OF TEN, owner 2027-01-01): the limits of tips, raise steps and waiting rules the server refuses. Words only; X-Api-Version 0.5."""
import json
import yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 356), c['version']
amounts, waiting = c['pricing']['tipAndRaiseMax'], c['arrivedWaiting']['rules']['limits']
for note in (amounts['note'], waiting['note']):
    for w in ('v0.18.356', 'reason invalid_document', 'may stay', 'nothing saved'):
        assert w in note, w
assert amounts['maxAmounts'] == 8
assert amounts['maxMinor'] == {'tips': {'SEK': 100000, 'EUR': 9500, 'TND': 300000}, 'raiseSteps': {'SEK': 50000, 'EUR': 4750, 'TND': 150000}}
assert {k: v for k, v in waiting.items() if k != 'note'} == {'freeWaitMin': [0, 60], 'perMin': [0, 1000], 'noShowAfterMin': [1, 60], 'noShowFee': [0, 1000], 'farPickupKm': [0.5, 50]}
# The contract's own defaults are inside the limits.
for country, d in c['configDefaults']['countries'].items():
    for key in ('tips', 'raiseSteps'):
        assert len(d[key]) <= 8 and all(0 < m['amountMinor'] <= amounts['maxMinor'][key][m['currency']] for m in d[key]), (country, key)
schemas = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))['components']['schemas']
assert 'contract.json#pricing.tipAndRaiseMax' in schemas['AmountOption']['description']
assert 'contract.json#arrivedWaiting.rules.limits' in schemas['WaitingRuleOverride']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.356 (' in md and 'contract.json#pricing.tipAndRaiseMax' in md
print('v0.18.356 ok')
