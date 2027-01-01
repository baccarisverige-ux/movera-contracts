#!/usr/bin/env python3
"""v0.18.367 (job TEN OF TEN, owner 2027-01-01): a payout with no zone in a payout run. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 367), c['version']
z = c['adminListFilters']['carZones']['noZone']
for w in ('v0.18.367', 'a call that changes something answers 403 zone_out_of_scope', 'one payout by its id answers 404 (payoutById)',
          "counts a payout that has no zone by its driver's first zone, as the list does", 'while the driver has no zone only an all-zones admin counts it'):
    assert w in z, w
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.367 (' in md
print('v0.18.367 ok')
