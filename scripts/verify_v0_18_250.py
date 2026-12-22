#!/usr/bin/env python3
# v0.18.250: words only (D14: with no road line the off-route check also measures against the straight line, 1 km of room).
import json
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 250), 'version 0.18.250 or later'
for p, old in c['textsBefore0_18_250'].items():
    if p == 'note':
        continue
    o = c
    for k in p.split('.'):
        o = o[k]
    assert isinstance(o, str) and o.startswith(old) and o != old, p  # additive: the old text stays at the start
r = c['onTrip']['rideCheck']['detection']['off_route']
assert 'ALSO measures against the straight line start → stops → drop-off' in r
assert 'offRouteKm + 1 km from that straight line' in r
assert 'With a stored road line, never against a straight line.' in r
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.250 (WORDS ONLY' in md + ch
assert '\nv0.18.243 (OLD SENTENCES' in md + ch
print('v0.18.250 words only: ok')
