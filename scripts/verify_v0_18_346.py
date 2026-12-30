#!/usr/bin/env python3
"""v0.18.346 (SOUND-VOICE-ACCESSIBILITY, owner 2026-12-30): CountryRules.driverSound start values, served as
DriverAppConfig.driverSound in GET /driver/config. Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 346), c['version']
D = c['configDefaults']['driverSound']
assert D == {"voiceId": "clear", "tripEvents": True, "deviceIssues": True, "navigationVoice": False, "navigationLower": False,
             "alwaysPlayRequests": True, "flash": False, "torch": True, "vibrate": True, "volume": 0.7}, D
ds = c['driverSound']
assert ds['since'] == '0.18.346'
assert ds['settings']['voiceIds'] == ["clear", "calm", "warm", "fast", "soft", "deep", "bright", "slow", "low", "strong"]
assert D['voiceId'] in ds['settings']['voiceIds'] and ds['settings']['ranges']['volume'] == [0, 1]
assert set(ds['settings']['fields']) == set(D)
assert 'settings.edit / settings.publish' in ds['settings']['where'] and 'configDefaults.driverSound' in ds['settings']['where']
assert '400 invalid_document' in ds['settings']['check'] and 'no other key' in ds['settings']['check']
assert 'GET /driver/config' in ds['apps'] and 'always complete' in ds['apps']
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
for k in D:
    if k not in ('voiceId', 'volume'):
        assert d['properties'][k]['type'] == 'boolean', k
assert S['CountryRules']['properties']['driverSound'] == {'$ref': '#/components/schemas/DriverSoundSettings'}
assert 'driverSound' not in S['CountryRules']['required']
assert S['DriverAppConfig']['properties']['driverSound']['allOf'] == [{'$ref': '#/components/schemas/DriverSoundSettings'}]
assert 'driverSound' not in S['DriverAppConfig']['required']
assert 'driverSound' not in S['RiderAppConfig']['properties'], 'nothing for the rider app'
assert 'v0.18.346' in y['paths']['/driver/config']['get']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
assert '`CountryRules.driverSound`' in md and 'Driver sounds (v0.18.346' in md
print('v0.18.346 ok')
