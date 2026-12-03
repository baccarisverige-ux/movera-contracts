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
# v0.18.199 moved the note word for word to CHANGELOG.md (Rule 21 / Rule 25).
assert '\nv0.18.194 (route + ETA everywhere' in md or '\nv0.18.194 (route + ETA everywhere' in open('CHANGELOG.md', encoding='utf-8').read()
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
# Fable round 4: whole-trip re-route count, quotes stop + alert, no straight-line texts left (old kept as *Before194).
assert 'WHOLE trip' in f['reroutes'] and 'never a re-route' in f['reroutes'] and 'quotesPerDay' in f['reroutes']
gl = c['googleRoadLines']
assert 'Quotes may use the whole limit' not in gl['dailyBudget'] and 'Quotes may use the whole limit' in gl['dailyBudgetBefore194']
def find_parent(key):
    stack = [c]
    while stack:
        o = stack.pop()
        if isinstance(o, dict):
            if key in o:
                return o
            stack.extend(o.values())
    raise AssertionError(key)
src = find_parent('sourceBefore194')
assert '(the straight line)' not in src['source'] and '(the straight line)' in src['sourceBefore194']
rid = find_parent('riderBefore194')
assert 'straight-line minutes only' not in rid['rider'] and 'straight-line minutes only' in rid['riderBefore194']
assert 'no map ever draws a straight line' in f['driver'] and f['driverBefore194']
assert 'never a straight-line guess in a live build' in f['driver'] and 'authRequired' in f['driver']
# Fable round 6: the real call rule in every text (old kept as *Before194).
g = c['googleRoadLines']
for k in ('calls', 'counter', 'atCap', 'setting'):
    assert g[k + 'Before194'], k
assert 'ALWAYS allowed' in g['calls'] and 'reroutesPerTrip per TRIP' in g['calls'] and 'SAFETY CEILING' in g['calls'] and 'default 20' in g['calls'] and 'daily budget' in g['calls'], 'calls'
assert 'ONE update BEFORE the call' in g['counter'] and 'route_reroutes' in g['counter'], 'counter'
assert 'safety ceiling' in g['atCap'] and 'first route of a leg is refused only by' in g['atCap'], 'atCap'
assert '10..50, default 20' in g['setting'] and 'SAFETY CEILING' in g['setting'], 'setting'
assert 'ALWAYS allowed' in f['reroutes'] and 'safety ceiling maxCallsPerTrip (default 20' in f['reroutes'] and f['reroutesBefore194'], 'reroutes'
_oa = open('openapi.yaml', encoding='utf-8').read()
_i = _oa.index('maxCallsPerTrip:')
# Fable round 7: the schema stays 1..50 (an old saved 1-4 still publishes/restores; below 10 reads as 20).
assert 'minimum: 1\n' in _oa[_i:_i + 200] and 'maximum: 50' in _oa[_i:_i + 200], 'openapi 1..50'
assert 'READS as 20' in _oa[_i:_i + 2000].replace('\n', ' ').replace('  ', ' ') or 'READS as' in _oa[_i:_i + 2000], 'openapi: below 10 reads 20'
assert 'SAFETY CEILING' in _oa[_i:_i + 1500].replace('\n', ' '), 'openapi text'
assert '10..50' in g['admin'] and 'Re-routes per trip' in g['admin'] and g['adminBefore194'], 'admin text'
assert 'on top of maxCallsPerTrip' not in c['routeEtaEverywhere']['note'] and 'on top of maxCallsPerTrip' not in open('CONTRACT.md', encoding='utf-8').read(), 'no on top of'
assert 'stays counted even when its store loses the race' in g['counter'], 'answered calls stay counted'
print('v0.18.194 ok')
