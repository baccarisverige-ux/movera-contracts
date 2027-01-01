#!/usr/bin/env python3
"""v0.18.361 (job TEN OF TEN, owner 2027-01-01): the car's places in the trip events follow the trip trace's 30 days. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 361), c['version']
live = c['liveDrivers']
assert live['traceKeepDays'] == 30
for w in ('trip GPS traces are deleted after traceKeepDays', 'v0.18.361', 'location and eta.legRoute', 'the event itself stays'):
    assert w in live['keep'], w
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.361 (' in md and 'are emptied after the same 30 days; the events stay' in md
print('v0.18.361 ok')
