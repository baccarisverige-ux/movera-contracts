#!/usr/bin/env python3
# v0.18.207 (owner 2026-12-07 "Add switch", APPLEBAR off-switch): RiderAppConfig.tabBar { nativeIos }
# (contract.json#tabBarSwitch, openapi part 2210). 0.18.206 stays reserved for CATEGORY-RULES-ANY (PR #241).
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 207), 'version 0.18.207 or later'
t = c['tabBarSwitch']
assert t['since'] == '0.18.207' and t['configPath'] == 'RiderAppConfig.tabBar'
for k in ('note', 'setting', 'server', 'admin', 'rider', 'driver'):
    assert isinstance(t[k], str) and t[k], k
assert c['configDefaults']['tabBarNativeIosOn'] is True, 'default on'
assert 'missing nativeIos = true' in t['setting'] and 'invalid_document' in t['setting'], 'missing = true, bad = 400'
assert 'ALWAYS serves tabBar' in t['server'], 'always served'
assert 'Native iOS tab bar (iOS 26)' in t['admin'] and 'Off = all riders get the classic bar at their next app start.' in t['admin']
assert 'history?limit=1' in t['allZones'] and 'country=<CC>' in t['allZones'], 'standard live read'
assert 'NEXT cold start' in t['rider'] and 'never swaps' in t['rider'] and 'last value' in t['rider'], 'rider keeps the last value'
fx = json.load(open('fixtures/config/rider_app_config.json'))
assert fx['tabBar'] == {'nativeIos': True}
S = yaml.safe_load(open('openapi.yaml'))['components']['schemas']
tb = S['RiderAppConfig']['properties']['tabBar']
assert tb['type'] == 'object' and tb['additionalProperties'] is False
assert tb['properties']['nativeIos']['type'] == 'boolean' and tb['properties']['nativeIos']['default'] is True
assert 'tabBar' not in S['RiderAppConfig'].get('required', []) and 'tabBar' not in S['DriverAppConfig']['properties']
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
assert '\nv0.18.207 (native iOS tab bar off-switch' in md + ch, 'note'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.207 ok')
