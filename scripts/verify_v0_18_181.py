#!/usr/bin/env python3
"""v0.18.181 (job 0.18.177) (trip radar hold = no new trips + offline after the trip; owner 2026-11-28): contract.json#nextTripsSwitch.
tripRadarHold, goOfflineAfterTrips.undo, driverHome.offlineHold (v0.18.176 wording), openapi part 1970 (text only), the
CONTRACT.md note and the v0.18.171 / v0.18.170 notes moved word for word to CHANGELOG.md (Rule 21 / Rule 25)."""
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 181), 'version 0.18.181 or later'
h = c['nextTripsSwitch']['tripRadarHold']
assert h['since'] == '0.18.181'
for k in ('note', 'off', 'on', 'undo', 'answer', 'offTrip', 'driverApp', 'admin', 'riderApp'):
    assert isinstance(h[k], str) and h[k], k
assert 'REVERSES THE 2026-11-11' in h['note'], 'says it reverses the 2026-11-11 behaviour'
assert 'offlineAfterTrip true' in h['off'] and 'offlineAfterTrip false' in h['on'] and 'nextTripsOff false' in h['undo']
assert 'never locked' in h['on'] and 'No new text' in h['driverApp']
assert 'nextTripsOff' in c['goOfflineAfterTrips']['undo'] and 'v0.18.181' in c['goOfflineAfterTrips']['undo']
assert 'parked' in c['driverHome']['offlineHold']['rule'] and c['driverHome']['offlineHold']['since'].startswith('0.18.176')
spec = yaml.safe_load(open('openapi.yaml'))
assert 'v0.18.181' in spec['paths']['/driver/next-trips']['post']['description']
assert 'v0.18.181' in spec['components']['schemas']['Driver']['properties']['offlineAfterTrip']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
# v0.18.185 moved the v0.18.181 note word for word to CHANGELOG.md (Rule 25); either file holds it.
assert 'v0.18.181 (job 0.18.177, trip radar hold' in md + ch and '**v0.18.181 (reverses' in md, 'notes'
for v in ('0.18.171', '0.18.170'):
    assert '\nv%s (' % v not in md and '\nv%s (' % v in ch, v + ' note moved'
assert md.count('\n') <= 1500, 'CONTRACT.md at most 1500 lines'
print('v0.18.181 tripRadarHold ok')
