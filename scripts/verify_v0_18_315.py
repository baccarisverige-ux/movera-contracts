#!/usr/bin/env python3
"""v0.18.315 (owner 2026-12-24): contract.json#liveLocation says that the switch is on by itself. Words only: the old texts stay
under textsBefore0_18_315, no default and no field changes; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 315), c['version']
L, old = c['liveLocation'], c['textsBefore0_18_315']
assert "each side opts in with a 'Share my location' switch" in old['liveLocation.note'] and 'opts in' not in L['note']
assert 'only while the ride screen is open' in old['liveLocation.send'] and 'only while the ride screen is open' not in L['send']
for t in ('from accept until pickup, also with the phone locked or another app in front', 'The rider is asked once', 'counts for that ride only', "Never on for a guest's ride"):
    assert t in L['send'], t
assert L['send'].endswith(old['liveLocation.send'].split('sends sharing false once.')[1]), 'the rest of send stays word for word'
assert 'starts off' in old['liveLocation.driverSide'] and 'starts off' not in L['driverSide'] and 'on by itself on every ride' in L['driverSide']
assert c['configDefaults']['liveLocationShare'] is False and c['configDefaults']['liveLocationSendEverySeconds'] == 8, 'the zone switch stays off by default'
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
api = ' '.join(json.dumps(o, ensure_ascii=False).split())
assert 'also with the phone locked or another app in front (v0.18.315' in api and 'only while the ride screen is open and the switch is on' not in api, 'openapi says it too'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.315 (LIVE LOCATION IS ON BY ITSELF' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.315 live location is on by itself: ok')
