#!/usr/bin/env python3
"""v0.18.289 (job W1-12, 2026-12-25): reservations.towardPickup and towardPickupBeforeMin are read by the server too when it
picks drivers, with the driver app's formula. Only added text; the settings and defaults are unchanged; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 289), c['version']
r = c['configDefaults']['reservations']
assert r['towardPickup'] is True and r['towardPickupBeforeMin'] == 60, 'the defaults stay'
rule = c['bookLater']['driver']['towardPickup']
for t in ('k = cos(from.lat in radians)', '\u2265 0.45', 'also when |t| or |o| is 0', 'Exclusive and Radar', 'Not for an offer an admin sends to one driver by hand', 'POST /offers/{offerId}/decline'):
    assert t in rule, t
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
props = o['components']['schemas']['DriverReservations']['properties']
assert rule in props['towardPickup']['description'] and 'v0.18.289' in props['towardPickupBeforeMin']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.289 (TOWARD THE BOOKED PICKUP' in notes and notes.count('v0.18.286 (BOOKED START ON EVERY DOOR') == 1
print('v0.18.289 toward the booked pickup: ok')
