#!/usr/bin/env python3
"""v0.18.267 (leading 2026-12-24 02:31; N5's question 1): the driver's quick reply "I'm here, outside" (here_outside) as an
OPTIONAL entry: offered to the admin for a country's driver list, never in the default lists; an app shows it only when the
list it reads has it. Words are a draft for the owner."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 267), c['version']
qr = c['chat']['quickReplies']
opt = qr['optional']
assert opt['driver'] == [{'id': 'here_outside', 'text': {'sv': 'Jag är här, utanför', 'fr': 'Je suis là, dehors', 'en': "I'm here, outside"}}], opt['driver']
assert opt.get('rider', []) == []
for w in ('admin', 'not in configDefaults', 'only when', 'DRAFT', 'at most 8', 'unknown_quick_reply'):
    assert w.lower() in opt['note'].lower(), w
# Never in the default lists: nothing changes for anyone until an admin adds it.
d = c['configDefaults']['chat']['quickReplies']
assert all(x['id'] != 'here_outside' for side in d.values() for x in side)
# Same rules as every entry: snake_case id, 1-60 characters per language.
for x in opt['driver']:
    assert x['id'].replace('_', '').isalpha() and x['id'].islower()
    assert all(1 <= len(t) <= 60 for t in x['text'].values()) and set(x['text']) == {'sv', 'fr', 'en'}
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert 'here_outside' in json.dumps(o['components']['schemas']['ChatSettings']['properties']['quickReplies'])
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
print('v0.18.267 optional quick reply here_outside: ok')
