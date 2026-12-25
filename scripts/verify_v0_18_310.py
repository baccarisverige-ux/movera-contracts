#!/usr/bin/env python3
"""v0.18.310 (LOC-3, Arrived in a garage; the boss's decision 2026-12-24 14:20 UTC, plan/reports/rider-location/BOSS-READING.md
last two parts; owner's order 14:16, PRIORITY 1.6): the server judges the Arrived tap (pickup and middle stop) on the place that
comes WITH the tap; a place up to 300 m wide may count when the last good place backs it; an arrival on a wide place is
marked for the admin. Technical only; same refusal codes. Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 310), c['version']
a = c['arriveWide']
assert a['since'] == '0.18.310'
assert a['numbers'] == {'maxCountMeters': 300, 'goodMeters': 100, 'goodPlaceMaxAgeSeconds': 600, 'arriveMaxMeters': 300, 'centrePlusWidthMaxMeters': 400}
for k in ('note', 'numbers', 'where', 'judge', 'good', 'wide', 'noWidth', 'farGood', 'fresh', 'oldApps', 'storedPlace', 'waitStart',
          'mark', 'refusals', 'tests', 'noWords', 'notTouched'):
    assert k in a, k
for t in ('POST /trips/{tripId}/arrive', 'POST /driver/trips/{tripId}/stops/{stopIndex}/arrive'):
    assert t in a['where'], t
assert 'WITH the tap' in a['judge'] and 'TripCommand.location' in a['judge'] and 'StopCommand.location' in a['judge']
assert 'exactly as today' in a['good']
for t in ('above 100 and at most 300', 'ALL', 'within 300 m', 'at most 600 s', 'PLUS the width is at most 400 m'):
    assert t in a['wide'], t
for t in ('none, 0, negative or not a number', 'never counts', "today's code"):
    assert t in a['noWidth'], t
assert 'judged as 300' not in json.dumps(a) and '0 = unknown' not in json.dumps(a)
assert 'leaveMeters' in a['where']
assert 'whatever its age' in a['farGood']
assert 'ageAtSendMs' in a['fresh'] and 'Never the phone' in a['fresh']
assert 'only for a tap that carries ageAtSendMs' in a['oldApps'] and 'unchanged' in a['oldApps']
assert 'never moves' in a['storedPlace']
assert "server's time of the tap" in a['waitStart']
for t in ('Waiting.arrivedOnWide', 'StopVisit.arrivedOnWide', 'admin', 'never'):
    assert t in a['mark'], t
for t in ('not_at_pickup', 'position_stale', 'not_at_stop', 'no new code'):
    assert t in a['refusals'], t
for t in ('301 m wide', '301 m away', '10 min 1 s', '9 min', 'marked', 'centre 151 m off refused', 'centre 150 m off', 'no width on the wide path refused'):
    assert t in a['tests'], t
# the rules this one builds on stay as they were
assert c['arrivedWaiting']['positionMaxAge']['note'].startswith('v0.18.14 (deep fix, stale / fake GPS for arrive)')
assert 'ARRIVE_MAX_METERS' in c['autoArrive']['stops']['tap']
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = o['components']['schemas']
for n in ('Waiting', 'StopVisit'):
    p = S[n]['properties']['arrivedOnWide']
    assert p['type'] == 'object' and 'arrivedOnWide' not in S[n]['required'], n
    assert (p['properties']['accuracy']['minimum'], p['properties']['accuracy']['maximum']) == (100, 300), n
    assert sorted(p['properties']) == ['accuracy', 'goodPlaceAgeSeconds', 'goodPlaceMeters'], n
assert S['Waiting']['required'] == ['arrivedAt', 'freeUntil', 'noShowAt', 'chargedSeconds']
assert S['StopVisit']['required'] == ['stopIndex', 'arrivedAt']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.310 (ARRIVED ON A WIDE PLACE' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.310 Arrived on a wide place (LOC-3): ok')
