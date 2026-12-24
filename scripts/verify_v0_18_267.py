#!/usr/bin/env python3
"""v0.18.267 (the boss's location decision 2026-12-24 11:42 UTC, plan/reports/rider-location/BOSS-READING.md point 4;
leading session 11:42): every position the driver app sends may carry GeoFix.ageAtSendMs, its age at sending counted with
the phone's running clock (a stopwatch, not a date). One optional field; the width (accuracy) is always sent; the app holds
nothing back and corrects no time; the server alone judges. X-Api-Version stays 0.5. Below the quick reply (02:51 rule)."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 267), c['version']
sa = c['sendAge']
assert sa['since'] == '0.18.267' and sa['note'].startswith('v0.18.267') and 'NEXT version' not in sa['note']
for key in ('field', 'width', 'appHoldsNothingBack', 'server', 'oldApps', 'notOut', 'backwardCompatible'):
    assert key in sa and sa[key], key
for w in ('GeoFix.ageAtSendMs', 'optional', 'whole milliseconds', 'running clock', 'not a date', 'measuredAt'):
    assert w in sa['field'], w
for w in ('accuracy', 'always', 'wide'):
    assert w in sa['width'], w
for w in ('received', 'minus ageAtSendMs', 'only judge'):
    assert w in sa['server'], w
for w in ('without ageAtSendMs', 'per batch', 'nothing is remembered per driver', 'in doubt'):
    assert w in sa['oldApps'], w
y = open('openapi.yaml', encoding='utf-8').read()
assert 'ageAtSendMs' in y and 'v0.18.267 (contract.json#sendAge)' in y
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
# The note: at the top of CONTRACT.md, or moved word for word to CHANGELOG.md by a later version (Rule 25).
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.267 (AGE AT SENDING' in notes and 'ageAtSendMs' in notes
print('v0.18.267 age at sending (GeoFix.ageAtSendMs): ok')
