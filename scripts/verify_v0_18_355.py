#!/usr/bin/env python3
"""v0.18.355 (job TEN OF TEN, owner 2027-01-01): the offline check of a booked ride also holds when its driver goes
offline later, before he starts the ride. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 355), c['version']
rule = c['bookLater']['driver']['reminders']
for words in ('Still offline offlineBackupAfterMin minutes after that', 'v0.18.355', 'when he goes offline later, before he starts the ride', 'still offline offlineBackupAfterMin minutes after going offline', 'a driver whose account is not active loses it at once'):
    assert words in rule, words
assert c['configDefaults']['reservations']['offlineBackupAfterMin'] == 5, 'the same number'
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.355 (' in md and 'when he goes offline later, before he starts the ride' in md
print('v0.18.355 ok')
