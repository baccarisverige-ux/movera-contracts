#!/usr/bin/env python3
"""v0.18.353 (job TEN OF TEN, owner 2027-01-01): a push goes only to a phone that is signed in. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 353), c['version']
rule = c['auth']['devices']['note']
for words in ('v0.18.353', 'a push goes only to a phone whose sign-in is alive when it is sent', 'a sign-in ended by the server loses its push address', '(signed_in_elsewhere, phone_changed, email_changed), once, and nothing else.'):
    assert words in rule, words
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.353 (' in md and 'contract.json#auth.devices.note' in md
print('v0.18.353 ok')
