#!/usr/bin/env python3
"""v0.18.185 (Share trip v3 + the Dela resestatus switches fix; owner 2026-11-29 "Yes, build v3"):
contract.json#shareTripV3, openapi Rider.safety / RiderSafetyUpdate tripShare + tripShareAuto (part 2010), the CONTRACT.md
note and the v0.18.181 note moved word for word to CHANGELOG.md (Rule 21 / Rule 25).
Run by scripts/verify.sh from the repository root (own file, Rule 25)."""
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 185), 'version 0.18.185 or later'
p = c['shareTripV3']
assert p['since'] == '0.18.185', 'since'
for k in ('note', 'sheet', 'whatsApp', 'sms', 'shareWithHidden', 'addContact', 'autoShare', 'preferences', 'migration', 'driver', 'admin', 'oldApps'):
    assert isinstance(p[k], str) and p[k], k
assert 'https://wa.me/<digits>?text=' in p['whatsApp'] and 'one at a time' in p['whatsApp'].lower() or 'One contact at a time' in p['whatsApp'], 'wa.me one after another'
assert 'NOT SHOWN' in p['shareWithHidden'] and 'Rule 21' in p['shareWithHidden'], 'Dela med hidden, kept'
assert 'shareTrips true' in p['addContact'] and 'PUT /rider/emergency-contacts' in p['addContact'], 'add contact saved on the server'
assert '0146' in p['migration'], 'migration 0146'
langs = p['texts']
assert set(langs) == {'sv', 'fr', 'en'} and set(langs['sv']) == set(langs['fr']) == set(langs['en']), 'texts sv/fr/en, same keys'
assert langs['sv']['shareTripViaWhatsApp'] == 'Dela via WhatsApp' and langs['sv']['shareTripAddNumber'] == 'Lägg till nummer', 'sv texts'
for lang, t in langs.items():
    for key in ('sent', 'next', 'done', 'total'):
        assert '{' + key + '}' in t['shareTripProgress'], lang + ' progress ' + key
spec = yaml.safe_load(open('openapi.yaml'))
sc = spec['components']['schemas']
rs, ru = sc['RiderSafety'], sc['RiderSafetyUpdate']
assert rs['required'] == ['pinAlways', 'tripShare', 'tripShareAuto'], 'RiderSafety required'
assert rs['properties']['tripShare']['type'] == 'boolean' and rs['properties']['tripShareAuto']['type'] == 'boolean', 'RiderSafety fields'
assert 'required' not in ru and ru['minProperties'] == 1 and ru['additionalProperties'] is False, 'RiderSafetyUpdate: any of the three'
assert set(ru['properties']) == {'pinAlways', 'tripShare', 'tripShareAuto'}, 'RiderSafetyUpdate fields'
assert 'v0.18.185' in spec['paths']['/rider/emergency-contacts']['put']['description'], 'emergency contacts put'
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'CONTRACT.md title'
assert '\nv0.18.185 (Share trip v3' in md + ch, 'note'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
assert 'v0.18.185 (Share trip v3; Rule 21 / Rule 25: moved from CONTRACT.md word for word' in ch, 'CHANGELOG move line'
assert '\nv0.18.181 (job 0.18.177' in ch and '\nv0.18.181 (' not in md, 'v0.18.181 note in CHANGELOG.md only'
print('v0.18.185 ok')
