#!/usr/bin/env python3
# v0.18.233 (job 32, owner 2026-12-22): Ride Check numbers, row switches, rules and texts (contract.json#onTrip.rideCheck).
import json, re, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 233), 'version 0.18.233 or later'
R, D = c['onTrip']['rideCheck'], c['configDefaults']['rideCheck']
S, X = R['settings'], R['detection']
assert (D['stopMinutes'], D['endFarMeters'], D['offRouteKm'], D['noAnswerSeconds'], D['repeatMinutes']) == (15, 5000, 2, 120, 10)
assert S['ranges']['endFarMeters'] == [100, 20000] and S['ranges']['stopMinutes'] == [1, 30]
sw = {k: D[k] for k in ('farCheckOn', 'stopCheckOn', 'routeCheckOn', 'longerCheckOn', 'crashCheckOn')}
assert sw == {'farCheckOn': True, 'stopCheckOn': True, 'routeCheckOn': True, 'longerCheckOn': False, 'crashCheckOn': True}, 'only longer is off'
assert 'farOn, stopOn, routeOn, crashOn and longerOn are not read.' in S['switches']
assert not {'farOn', 'stopOn', 'routeOn', 'crashOn', 'longerOn'} & (set(D) | set(S['fields'])), 'the old names are not used'
assert 'It promises no detection' in S['fields']['crashCheckOn'] and "'Not active yet'" in S['fields']['crashCheckOn']
assert 'default 15; 1–30' in S['fields']['stopMinutes'] and 'default 5000; 100–20000' in S['fields']['endFarMeters']
assert 'below about 10' not in json.dumps([S['fields'], X['long_stop']])
for k in ('stopMinutes', 'endFarMeters'):
    assert S['before0_18_233'][k] and 'default ' in S['before0_18_233'][k], k
for w in ('for as long as the phone keeps sending it, also when it is too old to be stored', 'never keeps a driver online and never counts for dispatch', 'says the car was moving is not standing time', 'a stop the car has not left'):
    assert w in X['long_stop'], w
for w in ('trips.route_polyline', 'After a route change the new line is stored', 'two positions in a row', 'at least 10 s apart', 'No stored line: ask when', 'than the pickup, or the farthest stop, was (after a route change: than the car was at the change), by more than offRouteKm'):
    assert w in X['off_route'], w
for w in ('accuracy up to 50 m', 'endFarMeters plus 1 km for each minute of its age', 'No good position = the server does not ask'):
    assert w in X['dropped_far'], w
assert 'at most 2 minutes old' not in X['dropped_far'] and 'not checked' not in X['off_route']
for t in (X['once'], R['ask']['noAnswer']):
    assert "An OK from one side never closes the other side's question." in t
assert 'is not asked again' in X['once'] and 'silence is still the signal' in R['ask']['noAnswer'] and 'without a safety case' not in json.dumps(R)
for k in ('long_stop', 'off_route', 'dropped_far', 'once'):
    assert X[k + 'Before0_18_233'].startswith('Replaced in v0.18.233'), k + ' old text kept (Rule 21)'
for k in ('long_stop', 'off_route', 'dropped_far'):
    assert set(R['texts'][k]) == {'en', 'sv', 'fr'} == set(R['textsBefore0_18_233'][k]), k
assert not re.search(r'[0-9]', json.dumps([R['texts'], {k: v for k, v in R['textsRider'].items() if k != 'note'}], ensure_ascii=False)), 'no number in a ride check text'
assert R['textsRider']['dropped_far'] == {'fr': "Le trajet s'est terminé loin de la destination."}
assert R['texts']['dropped_far']['fr'] == "La course s'est terminée loin de la destination."
p = yaml.safe_load(open('openapi.yaml'))['components']['schemas']['RideCheck']
q = p['properties']
assert q['stopMinutes']['default'] == 15 and q['endFarMeters']['default'] == 5000 and 'required' not in p
for k, v in sw.items():
    assert q[k]['type'] == 'boolean' and q[k]['default'] is v, k
assert not {'farOn', 'stopOn', 'routeOn', 'crashOn', 'longerOn'} & set(q)
md, ch = open('CONTRACT.md', encoding='utf-8').read(), open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500
assert '\nv0.18.233 (RIDE CHECK' in md + ch
_k = '\nv0.18.226 P1c (DRIVER-TRIP-DETAILS'
assert _k in ch and _k not in md and 'note moved in v0.18.233' in md
print('v0.18.233 ride check: ok')
