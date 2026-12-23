#!/usr/bin/env python3
"""v0.18.263 (L-MOVED-PICKUP-TERMINAL): a moved pickup names its terminal as a booking does (server main, namedOnTrip)."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 263), c['version']
pm = c['pickupWaiting']['pickupMove']
t = pm['terminal']
for w in ('PATCH /trips/{tripId}', 'exactly where the trip has it', 'keeps the trip', '30 m', 'airport_point_invalid', '400 invalid_request',
          'label without a point is dropped', 'the pickup stays as it was', 'version'):
    assert w.lower() in t.lower(), w
assert 'distance check (pickup_move_too_far) comes before the terminal check' in t and 'terminal check comes before' not in t, 'order as on server main'
q = pm['terminalQuestions']
assert set(q) == {'words', 'fewMetres'}
for l in ('sv', 'fr', 'en'):
    assert l in q['words']['proposal'], l
assert 'not in texts' in q['words']['note']
assert 'terminalInvalid' not in pm['texts'], 'the words wait for their yes'
v = c['airportPickup']['validation']
old = c['textsBefore0_18_263']['airportPickup.validation']
assert v.startswith(old) and 'v0.18.263' in v[len(old):] and 'PATCH /trips/{tripId}' in v[len(old):]
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert 'airport_point_invalid' in o['paths']['/trips/{tripId}']['patch']['description'].split('v0.18.263', 1)[1]
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v0.18.263') and len(md.split('\n')) <= 1500
print('v0.18.263 moved pickup terminal: ok')
