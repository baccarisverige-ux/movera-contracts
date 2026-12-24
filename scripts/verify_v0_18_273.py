#!/usr/bin/env python3
"""v0.18.273 (row ND-1, release session 13:36 via session A): GET /driver/earnings carries the driver's online time per
period (EarningsPeriod.onlineMinutes), counted by the same rules as bonusCampaigns.counting.onlineHours today, without the
campaign and area conditions. Technical only (no sentence for a person). Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 273), c['version']
ot = c['driverOnlineTime']
assert ot['since'] == '0.18.273'
for k in ('note', 'field', 'counting', 'periods', 'unknown', 'storage', 'notTouched', 'noWords'):
    assert k in ot, k
f = ot['counting']
for t in ('bonusCampaigns.counting.onlineHours', 'online or on_trip', 'accuracyMaxMeters', 'online_since', 'maxSpeedKmh',
          'gapMaxSeconds', 'receivedAt', 'first counted fix adds 0', 'no campaign', 'no area'):
    assert t in f, t
for t in ('report\'s timeZone', 'split', 'floor', 'never more than'):
    assert t in ot['periods'], t
assert 'quarter hour or finer' in ot['storage'] and 'per driver and zone-local hour' not in ot['storage']
assert 'absent' in ot['unknown'] and '0' in ot['unknown']
# the bonus counting text stays as it was (no change to the campaigns)
assert c['bonusCampaigns']['counting']['gapMaxSeconds'] == 120 and c['bonusCampaigns']['counting']['accuracyMaxMeters'] == 50
assert c['bonusCampaigns']['counting']['maxSpeedKmh'] == 200
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
ep = o['components']['schemas']['EarningsPeriod']
p = ep['properties']['onlineMinutes']
assert p['type'] == 'integer' and p['minimum'] == 0 and 'onlineMinutes' not in ep['required']
assert ep['required'] == ['periodStart', 'periodEnd', 'tripCount', 'gross', 'commission', 'tips', 'adjustments', 'net']
assert 'driverOnlineTime' in p['description']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.273 (DRIVER ONLINE TIME PER PERIOD' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.273 online time per period in GET /driver/earnings: ok')
