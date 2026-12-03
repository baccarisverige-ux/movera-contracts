#!/usr/bin/env python3
# v0.18.198 (owner 2026-12-03 "Stay online if quick", decision 3 amended): the reopen grace, a driver who reopens the
# app within DriverAppConfig.offers.autoOffline.reopenGraceSeconds stays online; Driver.resumeOnline (openapi part 2120).
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 198), 'version 0.18.198 or later'
g = c['reopenGrace']
assert g['since'] == '0.18.198' and g['default'] == 120 and g['range'] == [0, 600]
assert g['configPath'] == 'DriverAppConfig.offers.autoOffline.reopenGraceSeconds'
for k in ('note', 'off', 'server', 'admin', 'driver', 'rider'):
    assert isinstance(g[k], str) and g[k], k
assert 'resumeOnline' in g['server'] and 'on_trip' in g['note'] and 'reason' in g['admin']
assert c['configDefaults']['reopenGraceSeconds'] == 120
assert 'reopenGraceSeconds' in c['driverHome']['setOffline']['note'], 'decision 3 amended in setOffline'
assert 'app restarted while the driver was online sets him offline' in c['driverHome']['setOffline']['note'], 'old text kept'
fx = json.load(open('fixtures/config/driver_app_config.json'))
assert fx['offers']['autoOffline']['reopenGraceSeconds'] == 120
sc = yaml.safe_load(open('openapi.yaml'))['components']['schemas']
ao = sc['DriverAppConfig']['properties']['offers']['properties']['autoOffline']['properties']['reopenGraceSeconds']
assert ao['type'] == 'integer' and ao['minimum'] == 0 and ao['maximum'] == 600 and ao['default'] == 120
assert sc['Driver']['properties']['resumeOnline']['type'] == 'boolean'
assert 'resumeOnline' not in sc['Driver']['required']
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
assert '\nv0.18.198 (reopen grace' in md + ch, 'note'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.198 ok')
