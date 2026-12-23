#!/usr/bin/env python3
# v0.18.257 (owner decision 180, leading session 2026-12-23 11:30): the way to walk to the pickup, and the zone switch of the top-rated drivers row.
import json, yaml
c = json.load(open('contract.json'))
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
api = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = api['components']['schemas']
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 257)
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.257 (' in md + ch
cd = c['configDefaults']
assert cd['walkToPickupOn'] is True and cd['walkToPickupMaxMeters'] == 2000 and cd['topRatedRowOn'] is True
w = c['walkToPickup']
for k in ('note', 'setting', 'call', 'refusals', 'app', 'privacy'):
    assert k in w, k
for r in ('walk_to_pickup_off', 'walk_too_far', 'trip_not_live', 'rate_limited'):
    assert r in w['refusals'], r
R = S['RiderAppConfig']['properties']
wt = R['walkToPickup']['properties']
assert wt['on']['default'] is True and wt['maxMeters']['default'] == 2000 and wt['maxMeters']['minimum'] == 100 and wt['maxMeters']['maximum'] == 5000
assert R['topRatedRow']['properties']['on']['default'] is True
assert 'walkToPickup' not in S['RiderAppConfig'].get('required', []) and 'topRatedRow' not in S['RiderAppConfig'].get('required', [])
g = api['paths']['/trips/{tripId}/pickup-walk']['get']
assert g['x-actor'] == ['rider'] and {p.get('name') for p in g['parameters'] if 'name' in p} >= {'lat', 'lng'}
assert set(S['PickupWalk']['required']) == {'polyline', 'distanceMeters', 'durationSeconds'}
assert '409' in g['responses'] and '429' in g['responses']
t = c['topRatedRow']
assert 'decision 152' in t['rule'] and 'absent' in t['rule'] and 'hides' in t['rule']
print('v0.18.257 way to walk, top-rated row switch: ok')
# H2's three gaps (session A 11:46 / 11:53).
assert 'accepted, driver_to_pickup, arrived' in w['call'] and 'onTrip.routeChange.beforePickupStatuses' in w['call']
assert 'walk_route_unavailable' in w['refusals'] and 'routing_unavailable' not in w['refusals'] and 'never a straight-line guess' in w['refusals']
assert 'walk_too_soon' in w['refusals'] and 'retryAfterSeconds' in w['refusals'] and 'Retry-After' in w['refusals']
assert '503' in g['responses']
print('v0.18.257 H2 gaps: ok')
