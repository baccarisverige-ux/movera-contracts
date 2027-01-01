#!/usr/bin/env python3
"""v0.18.363 (job TEN OF TEN, owner 2027-01-01): Stripe's own payouts during a new bank pause. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 363), c['version']
words = c['payoutHold']['bankChange']['stripePayouts']
for w in ('v0.18.363', 'ends it and sends manual again', 'the original schedule is carried over and never read again', 'pausing = the manual setting is not confirmed by Stripe yet, also when it is sent again for a new hold'):
    assert w in words, w
assert 'not sent yet' not in words
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.363 (' in md and 'contract.json#payoutHold.bankChange.stripePayouts' in md
print('v0.18.363 ok')
