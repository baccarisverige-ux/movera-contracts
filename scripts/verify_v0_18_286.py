#!/usr/bin/env python3
"""v0.18.286 (job W1-14, 2026-12-25): POST /trips/{tripId}/head-to-pickup of a booked ride kept for later follows the rule of
POST /driver/reservations/{tripId}/start. Only added text on contract.json#bookLater.driver.start; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 286), c['version']
# contract.json#bookLater.driver.start as it stood at 0.18.285.
old = 'POST /driver/reservations/{tripId}/start \u2192 TripProjection (head_to_pickup, accepted \u2192 driver_to_pickup), from scheduledAt \u2212 onlineBeforeMin of the ride type; earlier \u2192 409 conflict, reason reservation_too_early.'
start = c['bookLater']['driver']['start']
assert start.startswith(old + ' v0.18.286 (W1-14; only added)'), 'the old text stays, text added'
new = start[len(old):]
for t in ('POST /trips/{tripId}/head-to-pickup', 'reservation.held true', '409 conflict, reason reservation_too_early', 'A live ride and a booked ride not kept for later: unchanged'):
    assert t in new, t
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert new.strip() in o['paths']['/driver/reservations/{tripId}/start']['post']['description']
step = o['paths']['/trips/{tripId}/head-to-pickup']['post']['description']
assert 'reservation_too_early' in step and 'POST /driver/reservations/{tripId}/start' in step, 'openapi says it on the step too'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.286 (BOOKED START ON EVERY DOOR' in notes and notes.count('v0.18.284 (CALL PUSH ALWAYS') == 1
print('v0.18.286 the booked start on every door: ok')
