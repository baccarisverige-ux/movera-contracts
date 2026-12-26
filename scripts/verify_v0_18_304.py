#!/usr/bin/env python3
"""v0.18.304 (SAFETY): the SOS SMS to the driver's emergency contacts says how old the place is when it is a last known
one, measured more than 120 seconds before the press. Words PROPOSED (the owner decides). X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 304), c['version']
s = c['sosContactsSms']
was = c['textsBefore0_18_304']['sosContactsSms.text']
assert s['text'].startswith(was) and 'placeAge' in s['text'][len(was):]
p = s['placeAge']
assert p['afterSeconds'] == c['liveDrivers']['staleAfterSeconds'] == 120
for t in ('v0.18.304', 'PROPOSED', 'more than afterSeconds', 'this driver press', 'measuredAt', 'texts.lastKnown', 'exactly as before', 'one SMS'):
    assert t in p['rule'], t
k = s['texts']['lastKnown']
assert k == {'sv': 'Senast kända position (för {n} min sedan): {link}', 'fr': 'Dernière position connue (il y a {n} min) : {link}', 'en': 'Last known position ({n} min ago): {link}'}
for lang in ('sv', 'fr', 'en'):
    assert 'Position' in s['texts']['sms'][lang] and '{link}' in s['texts']['sms'][lang], lang
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.304 (SOS SMS: AGE OF THE PLACE' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.304 the SOS SMS says how old a last known place is: ok')
