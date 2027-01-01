#!/usr/bin/env python3
"""v0.18.359 (job TEN OF TEN, owner 2027-01-01): the take-back of a started booked ride while its driver is silent. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 359), c['version']
when = c['bookedTakeBack']['whenChecked']
for w in ('v0.18.359', 'for this take-back alone from his latest known position', "the rider's cancel fee and the driver's notices", 'a live ride is never taken back', 'No position of him at all: this rule does not take the ride'):
    assert w in when, w
assert 'A check without a position changes nothing (the previous state and its clock stay).' in c['pickupWaiting']['headingCheck']['riderCancel']
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.359 (' in md and "after the start the rule goes on while the driver's phone is silent" in md
print('v0.18.359 ok')
