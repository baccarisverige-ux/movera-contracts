#!/usr/bin/env python3
"""v0.18.352 (job TEN OF TEN, owner 2027-01-01): a payout with no zone in a payout run; a payout by hand
of more than one payout shows every amount. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 352), c['version']
z = c['adminListFilters']['carZones']['noZone']
for w in ('v0.18.352', 'a call that changes something answers 403 zone_out_of_scope', 'one payout by its id answers 404 (payoutById)',
          "counts a payout that has no zone by its driver's first zone, as the list does", 'while the driver has no zone only an all-zones admin counts it'):
    assert w in z, w
b = c['adminApproval']['partB']
assert 'v0.18.352' in b['queueRun'] and 'every amount its approval makes' in b['queueRun'] and 'run { count, total' in b['queueRun']
assert 'v0.18.352' in b['actions']['payoutByHand'] and 'reason server_busy, and nothing is made' in b['actions']['payoutByHand']
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.352 (' in md
print('v0.18.352 ok')
