#!/usr/bin/env python3
"""v0.18.288 (jobs A 4 and A 5, 2026-12-25): DriverAppConfig.drivingLimits gains on, warnFirstMin, warnLastMin and
blockOnline; the defaults are the behaviour before. Only added; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 288), c['version']
today = {'maxHoursPerDay': 12, 'restMinutes': 30, 'resetAfterOfflineHours': 6, 'on': True, 'warnFirstMin': 30, 'warnLastMin': 10, 'blockOnline': True}
assert c['configDefaults']['drivingLimits'] == today, 'defaults = the behaviour before'
d = c['drivingLimits']
assert d['enforced'].startswith('Once counted time') and '0 = no limit' in d['enforced'], 'the old text stays'
assert set(d['switches']) == {'note', 'on', 'blockOnline', 'warnings', 'noLimit'}
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
s = o['components']['schemas']
props = s['DriverAppConfig']['properties']['drivingLimits']['properties']
assert {k: v['default'] for k, v in props.items()} == today, props
for k in ('warnFirstMin', 'warnLastMin'):
    assert (props[k]['type'], props[k]['minimum'], props[k]['maximum']) == ('integer', 1, 120)
assert 'required' not in s['DriverAppConfig']['properties']['drivingLimits'], 'an older document stays valid'
assert 'v0.18.288' in s['DrivingTime']['description']
assert json.load(open('fixtures/config/driver_app_config.json', encoding='utf-8'))['drivingLimits'] == today
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.288 (DRIVING LIMIT: ON, WARNINGS, BLOCK' in notes and notes.count('v0.18.285 (RIDE CHECK: THE REASON') == 1
print('v0.18.288 the driving limit switches: ok')
