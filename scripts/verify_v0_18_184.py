#!/usr/bin/env python3
"""v0.18.184 (SMS company Infobip first, 46elks as backup; owner 2026-11-26 "Infobip + 46elks en secours (Recommande)", 2026-11-29 "Switch to Infobip now"; drafted as 0.18.168):
contract.json#smsProviders, openapi CountryRules.smsSignIn.providerOrder and smsSignInOtherCountries.providerOrder
(optional), the CONTRACT.md note and the v0.18.179 note moved word for word to CHANGELOG.md (Rule 21 / Rule 25).
Run by scripts/verify.sh from the repository root (own file, Rule 25)."""
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 184), 'version 0.18.184 or later'
p = c['smsProviders']
assert p['since'] == '0.18.184', 'since'
for k in ('note', 'serverKeysNote', 'infobip', 'setting', 'fallback', 'logs', 'driver', 'rider', 'admin'):
    assert isinstance(p[k], str) and p[k], k
assert p['providers'] == ['infobip', '46elks'] and p['defaultOrder'] == ['infobip', '46elks'], 'providers + default order'
assert p['serverKeys'] == {'infobip': ['INFOBIP_BASE_URL', 'INFOBIP_API_KEY'], '46elks': c['smsSignIn']['serverKeys']}, 'server key names'
assert 'never two SMS for one code' in p['fallback'], 'no double send'
assert 'never the number, the text or the code' in p['logs'], 'privacy'
spec = yaml.safe_load(open('openapi.yaml'))
cr = spec['components']['schemas']['CountryRules']['properties']
for n in ('smsSignIn', 'smsSignInOtherCountries'):
    o = cr[n]['properties']['providerOrder']
    assert o['type'] == 'array' and o['items']['enum'] == p['providers'] and o['minItems'] == 1 and o['maxItems'] == 2 and o['uniqueItems'] is True, n
    assert o['default'] == p['defaultOrder'] and o['description'].startswith('v0.18.184 (contract.json#smsProviders): '), n + ' description'
    assert 'providerOrder' not in cr[n].get('required', []), n + ' optional'
assert 'v0.18.184' in spec['paths']['/auth/otp/request']['post']['description'], 'otp request'
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'CONTRACT.md title'
assert '\nv0.18.184 (SMS company Infobip first, 46elks as backup;' in md + ch, 'note'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
assert 'v0.18.184 (SMS companies; Rule 21 / Rule 25: moved from CONTRACT.md word for word' in ch, 'CHANGELOG move line'
assert '\nv0.18.179 (the driver\'s booked rides draw the real road route' in ch and '\nv0.18.179 (' not in md, 'v0.18.179 note in CHANGELOG.md only'
assert md.count('\nv0.18.174 (') == 0 and ch.count('\nv0.18.174 (price change at booking') == 1, 'one copy of the v0.18.174 note'
assert '/sms/3/messages' in p['infobip'] and 'Authorization: App <key>' in p['infobip'], 'Infobip SMS API v3'
assert 'with no Infobip keys every SMS goes out with 46elks' in p['note'], 'no keys = 46elks'
print('v0.18.184 ok')
