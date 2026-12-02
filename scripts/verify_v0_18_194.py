#!/usr/bin/env python3
"""v0.18.194 (owner 2026-12-01 "the route must ALWAYS be a real road route, never a straight line", "More Google calls",
"the ADMIN panel too"): contract.json#routeEtaEverywhere. Run by scripts/verify.sh."""
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 194), 'version 0.18.194 or later'
f = c['routeEtaEverywhere']
assert f['since'] == '0.18.194'
for k in ('note', 'neverStraight', 'postRoutes', 'wrongWay', 'reroutes', 'adminRead', 'eta', 'admin', 'driver', 'rider'):
    assert isinstance(f[k], str) and f[k], k
assert 'MORE than two points' in f['neverStraight'] and 'never drawn' in f['neverStraight']
assert 'default 8' in f['reroutes'] and '0 to 20' in f['reroutes'] and '1,000 quotes / 1,000 road lines' in f['reroutes']
assert 'offRouteMeters' in f['wrongWay'] and 'legRoute' in f['adminRead']
spec = yaml.safe_load(open('openapi.yaml'))
sc, paths = spec['components']['schemas'], spec['paths']
rl = sc['DispatchDocument']['properties']['liveTraffic']['properties']['roadLines']['properties']['reroutesPerTrip']
assert (rl['minimum'], rl['maximum'], rl['default']) == (0, 20, 8)
assert 'v0.18.194' in paths['/routes']['post']['description'] and 'v0.18.194' in paths['/admin/trips/{tripId}']['get']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
assert '\nv0.18.194 (route + ETA everywhere' in md
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
for k in ('legObject', 'legVersion', 'nextStop', 'pickupEta', 'arriveBy', 'history'):
    assert isinstance(f[k], str) and f[k], k
assert sc['TripProjection']['properties']['leg'] == {'$ref': '#/components/schemas/TripLeg'}
assert set(sc['TripLeg']['required']) == {'legId', 'target', 'polyline', 'meters', 'seconds', 'source', 'version', 'computedAt'}
assert 'legVersion' in sc['TripEta']['properties'] and 'nextStop' in sc['TripEta']['properties']
assert sc['Quote']['properties']['pickupEtaSeconds']['type'] == ['integer', 'null']
assert 'tripSeconds' in sc['TripProjection']['properties'] and f['tripSeconds']
assert 'pickupEtaSeconds' not in sc['Quote'].get('required', []) and 'three or more' in f['neverStraight'] and 'RE-ROUTES only' in f['reroutes'] and f['navigationMatch']
assert sc['RoadRoute']['properties']['points']['minItems'] == 0 and 'estimate' in sc['TripPath']['properties']['source']['enum']
assert f['oldApps'] and f['pickupEtaSource'] and f['rerouteTiming'] and 'stop' in f['navigationMatch']
assert '1,400' not in c['googleRoadLines']['dailyBudget'] and 'never calls Google' not in c['liveTraffic']['navigation']
assert 'PRICES share' in f['postRoutes'] and 'road-line share of the daily budget' not in f['note'] and 'else the straight line' not in c['googleRoadLines']['navigation'] and 'RE-ROUTES only' in f['reroutes']
print('v0.18.194 ok')
