#!/usr/bin/env python3
"""v0.18.353 (job TEN OF TEN, owner 2027-01-01): the erase also empties the copies of a name. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 353), c['version']
rule = c['accountDeletion']['erase']
for words in ('v0.18.353', "the rider's first name and her guests' names are also emptied in the stored pictures of her rides", "text messages sent to a driver's emergency contacts are deleted", 'What accountDeletion.kept lists stays as it is.'):
    assert words in rule, words
assert 'whether trip addresses' in c['accountDeletion']['kept'], 'addresses stay until decided'
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.353 (' in md and 'contract.json#accountDeletion.erase' in md
print('v0.18.353 ok')
