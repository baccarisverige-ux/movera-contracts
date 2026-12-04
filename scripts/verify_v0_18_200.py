#!/usr/bin/env python3
# v0.18.200 (owner 2026-12-03 "Busy but still can book", "V1 grey Busy pill"): Quote.availability and
# RiderAppConfig.busyLabel (contract.json#busyCategory, openapi part 2140).
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 200), 'version 0.18.200 or later'
b = c['busyCategory']
assert b['since'] == '0.18.200' and b['enum'] == ['available', 'busy', 'unknown']
assert b['configPath'] == 'RiderAppConfig.busyLabel'
for k in ('note', 'field', 'setting', 'server', 'admin', 'rider', 'driver'):
    assert isinstance(b[k], str) and b[k], k
assert 'never busy' in b['field'] and 'NOT refused' in b['server'] and 'never moves' in b['note'] and 'no popup' in b['note']
assert c['configDefaults']['busyLabel'] == {'on': True, 'text': {'sv': 'Upptagen', 'fr': 'Occupé', 'en': 'Busy'}}
assert 'Quote.availability' in c['routeEtaEverywhere']['pickupEta'] and 'null with no driver online' in c['routeEtaEverywhere']['pickupEta'], 'amended, old text kept'
fx = json.load(open('fixtures/config/rider_app_config.json'))
assert fx['busyLabel'] == c['configDefaults']['busyLabel']
sc = yaml.safe_load(open('openapi.yaml'))['components']['schemas']
q = sc['Quote']
assert q['properties']['availability']['enum'] == b['enum'] and 'availability' not in q['required']
bl = sc['BusyLabelSettings']
assert sc['RiderAppConfig']['properties']['busyLabel'] == {'$ref': '#/components/schemas/BusyLabelSettings'}
assert bl['properties']['on']['default'] is True and bl['additionalProperties'] is False
for k, d in (('sv', 'Upptagen'), ('fr', 'Occupé'), ('en', 'Busy')):
    t = bl['properties']['text']['properties'][k]
    assert t['default'] == d and t['minLength'] == 1 and t['maxLength'] == 24
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
assert "\nv0.18.200 (busy category" in md + ch, 'note'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.200 ok')
