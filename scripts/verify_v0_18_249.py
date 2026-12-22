#!/usr/bin/env python3
# v0.18.249: words only (M31: the room an old position gets at the far-finish check is at most 5 km).
import json
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 249), 'version 0.18.249 or later'
for p, old in c['textsBefore0_18_249'].items():
    if p == 'note':
        continue
    o = c
    for k in p.split('.'):
        o = o[k]
    assert isinstance(o, str) and o.startswith(old) and o != old, p  # additive: the old text stays at the start
d = c['onTrip']['rideCheck']['detection']['dropped_far']
assert 'endFarMeters + (1 km per minute of its age, never more than 5 km)' in d  # K (b): the cap is on the age part only
assert 'at most 5 km in all' not in d
assert 'No field, no number an admin sets.' in d
assert 'farFinishMaxKm' not in json.dumps(c)  # no new field
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.249 (WORDS ONLY' in md + ch
assert '\nv0.18.242 (REFUND SHARE WITH A DISCOUNT' in md + ch
print('v0.18.249 words only: ok')
