#!/usr/bin/env python3
"""v0.18.185 (job 0.18.180, cash always on; owner "Write nothing only keep it on cant turn it off"): contract.json#cashAlwaysOn,
the CONTRACT.md note (text only, no openapi part, no migration) and the v0.18.183 note moved word for word to CHANGELOG.md
(Rule 21 / Rule 25). Run by scripts/verify.sh from the repository root (own file, Rule 25)."""
import json
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 185), 'version 0.18.185 or later'
a = c['cashAlwaysOn']
assert a['since'] == '0.18.185', 'since'
for k in ('note', 'rule', 'server', 'driver', 'admin', 'rider'):
    assert isinstance(a[k], str) and a[k], k
assert 'cannot turn it off' in a['rule'], 'always on'
assert 'debtModel.driverOwes.cashOffers' in a['server'] and 'No field, no setting, no migration' in a['server'], 'server'
assert 'No new text' in a['driver'] and 'Kontantresor' in a['driver'], 'driver locked row, no new text'
assert 'cashOffers' in c['debtModel']['driverOwes'], 'owes-limit rule still there'
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
assert '\nv0.18.185 (job 0.18.180, cash always on;' in md + ch and a['note'] in md + ch, 'note'
assert md.count('\n') <= 1500, 'CONTRACT.md at most 1500 lines'
assert 'v0.18.185 (cash always on; Rule 21 / Rule 25: moved from CONTRACT.md word for word' in ch, 'CHANGELOG move line'
assert '\nv0.18.183 (car make/model picker;' in ch and '\nv0.18.183 (' not in md, 'v0.18.183 note in CHANGELOG.md only'
assert 'the v0.18.183 note moved in v0.18.185' in md, 'pointer'
print('v0.18.185 cashAlwaysOn ok')
