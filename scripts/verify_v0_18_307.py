#!/usr/bin/env python3
"""v0.18.307: the road line of a ride (trips.route_polyline) is kept when the rider changes the route before boarding: the
line the new price was worked out on replaces the old one, with no new Google call. After boarding it is empty as before.
Words only, nothing new on the wire. X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 307), c['version']
a = c['offerRouteLine']['afterChange']
for t in ('while searching', 'until the rider is on board', 'route_quotes.route_polyline', 'No extra Google call', 'After boarding',
          'an estimate', 'Known limit', 'straight line'):
    assert t in a, t
for k, f in (('offerRouteLine', 'offer'), ('riderTripRouteLine', 'trip'), ('reservationRouteLine', 'reservation')):
    t = c[k][f]
    assert 'a route change cleared it' not in t and 'a route change after boarding' in t, k
    assert 'offerRouteLine.afterChange' in t, k
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = o['components']['schemas']
for n in ('Offer', 'TripProjection', 'DriverReservation'):
    p = S[n]['properties']['routePolyline']
    assert p['type'] == 'string' and 'v0.18.307 (contract.json#offerRouteLine.afterChange)' in p['description'], n
    assert 'routePolyline' not in S[n].get('required', []), n
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.307 (ROUTE KEPT AFTER A CHANGE' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.307 the road line is kept after a route change before boarding: ok')
