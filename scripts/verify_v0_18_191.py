#!/usr/bin/env python3
"""v0.18.191 (owner 2026-11-30 "Yes, fix both", "Also can show at any Time when try to cancel", "when clic pickup incorrect
Ask same way to adjust pickup"): contract.json#cancelFreeAnyTime (keep-waiting stop always the free cancel while
searching, upgrade-quote optional { context: cancel_sheet }, the rider's Adjust pickup box). Run by scripts/verify.sh."""
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 191), 'version 0.18.191 or later'
f = c['cancelFreeAnyTime']
assert f['since'] == '0.18.191'
for k in ('note', 'keepWaitingStop', 'upgradeAnyTime', 'pickupAdjust', 'popup', 'admin', 'driver'):
    assert isinstance(f[k], str) and f[k], k
assert 'ALWAYS the normal free rider cancel' in f['keepWaitingStop'] and 'only to answer wait' in f['keepWaitingStop']
assert 'cancel_sheet' in f['upgradeAnyTime'] and 'upgrade_not_yet' in f['upgradeAnyTime'] and 'upgradeOffer.on' in f['upgradeAnyTime']
assert 'Justera upphämtning i stället?' in f['pickupAdjust']
assert 'cancel_sheet' in c['upgradeWhileSearching']['quote'] and 'v0.18.191' in c['noDriverNearby']['riderAnswer']
assert c['configDefaults']['dispatch']['zone']['upgradePopup'] == {'seconds': 25, 'sound': True}, 'owner: 25 s, sound on'
assert 'once per search' in f['popup'].lower() or 'ONCE per search' in f['popup']
assert 'no count-down' in f['upgradeAnyTime']
spec = yaml.safe_load(open('openapi.yaml'))
sc, paths = spec['components']['schemas'], spec['paths']
assert sc['UpgradeQuoteRequest']['properties']['context']['enum'] == ['cancel_sheet'] and 'required' not in sc['UpgradeQuoteRequest']
q = paths['/trips/{tripId}/upgrade-quote']['post']
assert q['requestBody'] == {'required': False, 'content': {'application/json': {'schema': {'$ref': '#/components/schemas/UpgradeQuoteRequest'}}}}
assert sc['DispatchDocument']['properties']['upgradePopup'] == {'$ref': '#/components/schemas/UpgradePopupSettings'}
assert sc['UpgradePopupSettings']['properties']['seconds']['default'] == 25 and sc['UpgradeQuote']['properties']['popup'] == {'$ref': '#/components/schemas/UpgradePopupSettings'}
assert 'v0.18.191' in paths['/trips/{tripId}/keep-waiting']['post']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
assert '\nv0.18.191 (cancel free' in md + ch, 'note'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.191 ok')
