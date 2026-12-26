#!/usr/bin/env python3
"""v0.18.322 (owner 2026-12-25 "Yes, 30 days"): the erase of an account also removes the contacts the person had before and a
number typed for a change and never confirmed; only the person's own rows. Text only; the older text stays word for word."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 322), c['version']
e = c['accountDeletion']['erase']
assert e.startswith('v0.18.134: 30 days after the request') and 'timed clean-ups (90 / 30 / 30 days). v0.18.322' in e, 'the older text stays, the new sentence follows it'
new = e[e.index('v0.18.322'):]
for t in ('phone numbers and e-mails the person had before', 'typed for a change and never confirmed', 'same run', "only the person's own rows", 'stay', 'accountDeletion.kept'):
    assert t in new, t
o = ' '.join(open('openapi.yaml', encoding='utf-8').read().split())
assert o.count('typed for a change and never confirmed') == 2, 'both delete-account calls carry the text'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.322 (OLD CONTACTS GO WITH THE ERASE' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.322 old contacts go with the erase: ok')
