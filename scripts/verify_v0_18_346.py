#!/usr/bin/env python3
"""v0.18.346 (SOUND-VOICE-ACCESSIBILITY, owner 2026-12-30): CountryRules.driverSound start values, served as
DriverAppConfig.driverSound in GET /driver/config. Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 346), c['version']
D = c['configDefaults']['driverSound']
assert D == {"voiceId": "clear", "tripEvents": True, "deviceIssues": True, "batteryWarnFirst": 25, "batteryWarnSecond": 15,
             "batteryWarnCritical": 5, "navigationVoice": False, "navigationLower": False,
             "alwaysPlayRequests": True, "flash": False, "torch": True, "vibrate": True, "volume": 0.7}, D
ds = c['driverSound']
assert ds['since'] == '0.18.346'
assert ds['settings']['voiceIds'] == ["clear", "calm", "warm", "fast", "soft", "deep", "bright", "slow", "low", "strong"]
assert D['voiceId'] in ds['settings']['voiceIds'] and ds['settings']['ranges']['volume'] == [0, 1]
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
assert 'configDefaults.driverSound' in ds['olderServer'] and 'always wins' in ds['driverChoiceWins']
assert 'only while flash is on' in ds['settings']['fields']['torch']
y = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = y['components']['schemas']
d = S['DriverSoundSettings']
assert d['additionalProperties'] is False and 'required' not in d
assert list(d['properties']) == list(ds['settings']['fields'])
for k, v in D.items():
    assert d['properties'][k]['default'] == v, k
assert d['properties']['voiceId']['enum'] == ds['settings']['voiceIds']
assert (d['properties']['volume']['type'], d['properties']['volume']['minimum'], d['properties']['volume']['maximum']) == ('number', 0, 1)
for k in ('batteryWarnFirst', 'batteryWarnSecond', 'batteryWarnCritical'):
    q = d['properties'][k]
    assert (q['type'], q['minimum'], q['maximum']) == ('integer', R[k][0], R[k][1]), k
for k in D:
    if k not in ('voiceId', 'volume') and not k.startswith('batteryWarn'):
        assert d['properties'][k]['type'] == 'boolean', k
assert S['CountryRules']['properties']['driverSound'] == {'$ref': '#/components/schemas/DriverSoundSettings'}
assert 'driverSound' not in S['CountryRules']['required']
assert S['DriverAppConfig']['properties']['driverSound']['allOf'] == [{'$ref': '#/components/schemas/DriverSoundSettings'}]
assert 'driverSound' not in S['DriverAppConfig']['required']
assert 'driverSound' not in S['RiderAppConfig']['properties'], 'nothing for the rider app'
assert 'v0.18.346' in y['paths']['/driver/config']['get']['description']
assert 'sends no config_published' in y['paths']['/driver/config']['get']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'no stream event' in md and 'batteryWarnCritical' in md and 'battery_warn_order' in md
assert '`CountryRules.driverSound`' in md and 'Driver sounds (v0.18.346' in md
print('v0.18.346 ok')
