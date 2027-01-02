#!/usr/bin/env python3
"""v0.18.361 (job TEN OF TEN, owner 2027-01-01): the offline check of a booked ride also holds when its driver goes
offline later, before he starts the ride. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 361), c['version']
rule = c['bookLater']['driver']['reminders']
for words in ('Still offline offlineBackupAfterMin minutes after that', 'v0.18.361', 'when he goes offline later, before he starts the ride', 'still offline offlineBackupAfterMin minutes after going offline', 'a driver whose account is suspended loses it at once', 'a driver whose account is suspended gets no push'):
    assert words in rule, words
assert c['configDefaults']['reservations']['offlineBackupAfterMin'] == 5, 'the same number'
assert 'leaves it his current trip, and he starts it as one' in c['bookLater']['driver']['keep']
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.361 (' in md and 'when he goes offline later, before he starts the ride' in md
api = open('openapi.yaml', encoding='utf-8').read()
for text in (md, api, open('tools/gen_openapi.py', encoding='utf-8').read()):
    flat = ' '.join(text.split())
    for words in ('a suspended driver loses it at once, also while he is on another trip', 'A current or started trip is never taken by this timer'):
        assert words in flat, words
    assert 'Only an OFFLINE driver loses the ride' not in flat
assert 'a ride that is his current trip or is started is never taken by it' in md
print('v0.18.361 ok')
