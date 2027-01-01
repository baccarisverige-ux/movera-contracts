#!/usr/bin/env python3
"""v0.18.354 (job TEN OF TEN, owner 2027-01-01): what a ride is worth to the next driver when it loses its driver before
boarding. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 354), c['version']
rule = next(r for r in c['dispatch']['rules'] if r.startswith('a driver cancel that sends the trip back to searching'))
for words in ('the driver who cancelled stays in asked', 'v0.18.354', "the next driver's pay is the ride's pay as it stands at that moment", "the first driver's pickup pay, staff's change of his pay and his waiting money are not carried over", "the rider's price holds no waiting money of a driver who is gone"):
    assert words in rule, words
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.354 (' in md and "The next driver's pay (v0.18.354)" in md
print('v0.18.354 ok')
