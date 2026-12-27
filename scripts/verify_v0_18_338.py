#!/usr/bin/env python3
"""v0.18.338 (SHARE MY LOCATION ON BY DEFAULT; owner 2026-12-27, Rules plan/PRIORITY.md "T20 part 4 decided"): the zone
default for live location sharing becomes ON (configDefaults.liveLocationShare true). Only the default: a zone's own saved
liveLocation.share is served unchanged; no database step rewrites a row. Nothing new on the wire. X-Api-Version 0.5."""
import json
import yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 338), c['version']
assert c['configDefaults']['liveLocationShare'] is True, 'the default is ON'
ll = c['liveLocation']
s = ll['setting']
assert 'default configDefaults.liveLocationShare TRUE' in s and 'FALSE' not in s, 'setting says the default is on'
for t in ('a zone\'s own saved share is served unchanged', 'stored value, else the default'):
    assert t in s, t
d = ll['defaultOn']
assert d['since'] == '0.18.338' and d['owner'] == 'Rider + all places on'
for t in ('only the default', 'own saved', 'No database step', 'X-Api-Version stays 0.5', 'nothing new on the wire'):
    assert t in d['rule'], t
spec = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
share = spec['components']['schemas']['RiderAppConfig']['properties']['liveLocation']['properties']['share']
assert share == {'type': 'boolean', 'default': True}, share
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.338 (SHARE MY LOCATION ON BY DEFAULT' in md
print('v0.18.338 share my location on by default: ok')
