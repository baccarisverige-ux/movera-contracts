#!/usr/bin/env python3
"""v0.18.360 (job TEN OF TEN, owner 2027-01-01): a held share tried again sends what is the driver's at that moment. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 360), c['version']
words = c['cardPayments']['transferRefused']
for w in ('v0.18.360', 'the weekly payout with the same amount', 'the release of a held share with the amount that is his at that moment', 'never the amount of an earlier try', 'Stripe is asked whether the first transfer exists', "nothing is sent again and the kept part follows the rule for a share already paid"):
    assert w in words, w
assert 'the rest is paid to him' in c['cardPayments']['disputes']
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.360 (' in md and 'contract.json#cardPayments.transferRefused' in md
print('v0.18.360 ok')
