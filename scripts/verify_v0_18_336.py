#!/usr/bin/env python3
"""THE TURNS, shape A (v0.18.336): the driver's line and turn steps from Movera's own route server, one switch per zone,
missing = on, held back by the route server's address. Additive, optional; nothing removed or renamed; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 336), c['version']
t = c['ownTurns']
for k in ('note', 'setting', 'connection', 'areas', 'where', 'numbers', 'googleAsks', 'routedBy', 'oneMaker', 'guard', 'neverSlower', 'steps', 'latinNames', 'notChanged', 'adminSwitch', 'apps'):
    assert isinstance(t.get(k), str) and t[k], k
assert [a['id'] for a in t['areaList']] == ['IDF', 'STO', 'TUN']
assert t['routedByValues'] == ['google', 'own', 'none']
assert 'OSRM_URL' in t['connection'] and 'OWN_ROUTES_URL' in t['connection'] and 'never read' in t['connection']
assert 'trips.eta_route' in t['numbers'] and 'never' in t['numbers']
assert '200 m' in t['guard'] and 'googleRoadLines.rider' in t['guard'] and 'no new number' in t['guard'] and 'offRouteKm' not in t['guard']
assert 'more than 200 m from the line' in c['googleRoadLines']['rider']
h = t['headingCheck']
assert 'OUR kept line' in h and "Google's speed" in h and 'exactly as before' in h and 'fell back' in h
assert 'headingCheck' not in t['notChanged']
assert '0255' in t['oneMaker'] and 'turn_line' in t['oneMaker']
assert '500 ms' in t['neverSlower'] and '5 failures' in t['neverSlower'] and '60 s' in t['neverSlower']
assert 'ownTurns' in c['configDocs']['keptKeys']['dispatch']
assert 'Missing = ON' in t['setting'] and 'only { on: false }' in t['setting'] and t['settingBefore0_18_336_on'].startswith('DispatchDocument.ownTurns { on }')
assert 'Arabic-Indic digit' in t['latinNames'] and t['latinNamesBefore0_18_336_digits']
assert 'off by default' not in t['note']
lt = c['liveTraffic']
for k in ('noOsrm', 'note', 'routeSourceRule'):
    old = lt[k + 'Before0_18_336']
    assert lt[k].startswith(old) and 'contract.json#ownTurns' in lt[k][len(old):], k
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = o['components']['schemas']
d = S['DispatchDocument']['properties']['ownTurns']
assert d['type'] == 'object' and d['required'] == ['on'] and d['additionalProperties'] is False and list(d['properties']) == ['on']
assert 'missing = on' in d['properties']['on']['description'].lower() and 'missing or false = off' not in d['properties']['on']['description']
r = S['OsrmRouteResponse']['properties']['routedBy']
assert r['enum'] == ['google', 'own', 'none'] and 'contract.json#ownTurns' in r['description']
assert S['OsrmRouteResponse']['properties']['source']['enum'] == ['google', 'stored', 'estimate']
assert 'contract.json#ownTurns' in json.dumps(S['OsrmRoute'], ensure_ascii=False)
assert 'contract.json#ownTurns' in o['paths']['/routes/driving/{coordinates}']['get']['description']
# T5: wrong steps are silenced or repaired in the ONE step function; the old steps text is kept.
T = c['ownTurns']
w = T['wrongSteps']
for t in ('silenced', 'arrow and words go', 'join the step before', 'the line stays whole', 'intersections', 'exit number',
          'cannot be confirmed', 'exit roundabout', 'wrong side', 'bearings', '30 m', '20 degrees', 'never a merge',
          'unsaid', '45 degrees', 'straighter', 'cut', 'the words the app already has', 'no new words'):
    assert t in w.lower(), t
assert T['steps'].startswith(T['stepsBefore0_18_336_wrong']) and 'contract.json#ownTurns.wrongSteps' in T['steps'][len(T['stepsBefore0_18_336_wrong']):]
print('v0.18.336 the turns (own route server): ok')
