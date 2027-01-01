#!/usr/bin/env python3
"""v0.18.346 (SOUND-VOICE-ACCESSIBILITY, owner 2026-12-30): CountryRules.driverSound start values, served as
DriverAppConfig.driverSound in GET /driver/config. Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 346), c['version']
D = c['configDefaults']['driverSound']
assert D == {"tripVoice": True, "offerSoundStart": "movera", "tripEvents": True, "deviceIssues": True, "batteryWarnFirst": 25, "batteryWarnSecond": 15,
             "batteryWarnCritical": 5, "navigationVoice": False, "navigationLower": False,
             "alwaysPlayRequests": True, "flash": False, "torch": True, "vibrate": True, "volume": 0.7}, D
ds = c['driverSound']
assert ds['since'] == '0.18.346'
IDS = ["movera", "sonar", "echo", "hop", "twin", "ladder", "blip", "signal", "glide", "knock", "wave"]
os_ = ds['offerSounds']
assert ds['settings']['offerSoundIds'] == IDS == os_['ids'], 'the 11 offer sounds the owner approved'
assert os_['names'] == {i: i.capitalize() for i in IDS} and 'same in every language' in os_['namesRule']
assert 'unknown_offer_sound' in os_['driverChoice'] and 'missing = unchanged' in os_['driverChoice'] and 'null = back' in os_['driverChoice']
assert "the trip zone's CountryRules.driverSound.offerSoundStart" in os_['push'] and 'never sent the key) exactly today' in os_['push'] and "movera is always exactly today's push" in os_['push']
assert 'marks the driver' in os_['driverChoice']
assert 'a saved id (movera included) wins' in os_['push'] and 'only when nothing is saved' in os_['push']
nat = c['driverOffers']['push']['native']
assert (nat['androidChannel'], nat['soundFile'], nat['iosSound'], nat['androidQuietChannel']) == ('movera_offers', 'movera_offer', 'movera_offer.caf', 'movera_offers_quiet'), 'today unchanged'
assert list(nat['offerSounds']) == IDS[1:]
for i, v in nat['offerSounds'].items():
    assert v == {'androidChannel': f'movera_offers_{i}', 'soundFile': f'movera_offer_{i}', 'iosSound': f'movera_offer_{i}.caf'}, i
assert 'offerSoundId' in c['driverOffers']['push']['data']
assert 'voiceIds' not in ds['settings'] and 'voiceId' not in D, 'one man voice, on/off only (owner 19:05 UTC)'
assert 'one man voice, on/off only' in ds['settings']['fields']['tripVoice'] and ds['settings']['ranges']['volume'] == [0, 1]
assert set(ds['settings']['fields']) == set(D)
assert 'settings.edit / settings.publish' in ds['settings']['where'] and 'configDefaults.driverSound' in ds['settings']['where']
R = ds['settings']['ranges']
assert (R['batteryWarnFirst'], R['batteryWarnSecond'], R['batteryWarnCritical']) == ([5, 50], [5, 50], [1, 20]), R
assert D['batteryWarnCritical'] < D['batteryWarnSecond'] < D['batteryWarnFirst']
assert ds['settings']['order'].startswith('batteryWarnCritical < batteryWarnSecond < batteryWarnFirst')
assert '400 invalid_request, reason battery_warn_order' in ds['settings']['check']
assert 'blinks white 3 times' in ds['settings']['fields']['flash'] and 'phone light flashes' in ds['settings']['fields']['flash']
assert '400 invalid_document' in ds['settings']['check'] and 'no other key' in ds['settings']['check']
assert 'GET /driver/config' in ds['apps'] and 'always complete' in ds['apps']
assert 'sends no config_published' in ds['noPush'] and 'next GET /driver/config' in ds['noPush']
assert 'configDefaults.driverSound' in ds['olderServer'] and 'always wins' in ds['driverChoiceWins'] and 'never stores' not in ds['driverChoiceWins'] and 'stores only the driver' in ds['driverChoiceWins']
assert 'only while flash is on' in ds['settings']['fields']['torch']
y = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = y['components']['schemas']
d = S['DriverSoundSettings']
assert d['additionalProperties'] is False and 'required' not in d
assert list(d['properties']) == list(ds['settings']['fields'])
for k, v in D.items():
    assert d['properties'][k]['default'] == v, k
assert (d['properties']['volume']['type'], d['properties']['volume']['minimum'], d['properties']['volume']['maximum']) == ('number', 0, 1)
for k in ('batteryWarnFirst', 'batteryWarnSecond', 'batteryWarnCritical'):
    q = d['properties'][k]
    assert (q['type'], q['minimum'], q['maximum']) == ('integer', R[k][0], R[k][1]), k
for k in D:
    if k not in ('volume', 'offerSoundStart') and not k.startswith('batteryWarn'):
        assert d['properties'][k]['type'] == 'boolean', k
assert d['properties']['offerSoundStart']['enum'] == IDS
assert S['OfferSoundId']['enum'] == IDS
assert S['DriverPreferences']['properties']['offerSoundId']['allOf'] == [{'$ref': '#/components/schemas/OfferSoundId'}] and 'offerSoundId' not in S['DriverPreferences']['required']
assert S['DriverPreferencesUpdate']['properties']['offerSoundId']['oneOf'] == [{'$ref': '#/components/schemas/OfferSoundId'}, {'type': 'null'}] and S['DriverPreferencesUpdate']['required'] == ['categoriesOff']
assert S['AdminDriverPreferences']['properties']['offerSoundId']['oneOf'][0] == {'$ref': '#/components/schemas/OfferSoundId'} and 'offerSoundId' not in S['AdminDriverPreferences']['required']
assert S['CountryRules']['properties']['driverSound'] == {'$ref': '#/components/schemas/DriverSoundSettings'}
assert 'driverSound' not in S['CountryRules']['required']
assert S['DriverAppConfig']['properties']['driverSound']['allOf'] == [{'$ref': '#/components/schemas/DriverSoundSettings'}]
assert 'driverSound' not in S['DriverAppConfig']['required']
assert 'driverSound' not in S['RiderAppConfig']['properties'], 'nothing for the rider app'
assert 'v0.18.346' in y['paths']['/driver/config']['get']['description']
assert 'sends no config_published' in y['paths']['/driver/config']['get']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
top = next(line for line in md.split('\n') if line.startswith('v0.18.346 ('))  # its own note, also under a newer one
assert 'no database step' not in top and 'database step 0258' in top and 'never stores it' not in top
assert 'never stores' not in d['description'] and 'stores only the driver' in d['description']
assert 'offerSoundStart' in md and 'offerSoundId' in md and 'tripVoice' in md and 'voiceId' not in md and 'no stream event' in md and 'batteryWarnCritical' in md and 'battery_warn_order' in md
assert '`CountryRules.driverSound`' in md and 'Driver sounds (v0.18.346' in md
print('v0.18.346 ok')
