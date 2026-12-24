#!/usr/bin/env python3
"""v0.18.265 (Q108 answered 2026-12-24 04:44, technical): CreditPairRow.weeksOver may be 0 (minimum 0), the true value on a
?samePerson=true row whose pair never reached the threshold in one payout week (v0.18.261). Only that field changes."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 265), c['version']
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
row = o['components']['schemas']['CreditPairRow']
w = row['properties']['weeksOver']
assert w['type'] == 'integer' and w['minimum'] == 0, w
assert 'samePerson=true' in w['description'] and '0' in w['description'], w['description']
assert 'weeksOver' in row['required']
# No other field of the row changed.
for k, v in row['properties'].items():
    if k in ('trips', 'creditTrips', 'walletTrips'):
        assert v.get('minimum') in (0, 1), (k, v)
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
# The note: at the top of CONTRACT.md, or moved word for word to CHANGELOG.md by a later version (Rule 25).
note = [l for l in md.split('\n') + open('CHANGELOG.md', encoding='utf-8').read().split('\n') if l.startswith('v0.18.265 (Q108')]
assert len(note) == 1 and 'CreditPairRow.weeksOver' in note[0], note
print('v0.18.265 weeksOver minimum 0: ok')
