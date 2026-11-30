#!/usr/bin/env python3
"""v0.18.190 (dispatch: coming back to a driver; owner 2026-11-30 "Yes, build"): contract.json#dispatchReoffer, the
DispatchDocument.reoffer schema (openapi part 2050), the CONTRACT.md note and the v0.18.181 note moved word for word to
CHANGELOG.md (Rule 21 / Rule 25). Run by scripts/verify.sh from the repository root (own file, Rule 25)."""
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 190), 'version 0.18.190 or later'
r = c['dispatchReoffer']
assert r['since'] == '0.18.190', 'since'
d = r['defaults']
assert d == {'afterExclusive': True, 'afterRadar': True, 'as': 'either', 'othersFirst': {'on': False, 'drivers': 2}, 'waitSeconds': 0}, 'defaults = today'
assert r['asValues'] == ['either', 'exclusive', 'radar'], 'as values'
assert r['ranges'] == {'othersFirstDrivers': [1, 10], 'waitSeconds': [0, 600]}, 'ranges'
for k in ('note', 'rule', 'legacy', 'server', 'admin', 'driver', 'rider'):
    assert isinstance(r[k], str) and r[k], k
assert 'reaskLimit reached' in r['rule'] and 'wins always' in r['rule'], 'limit wins'
assert 'Missing reoffer = the behaviour before v0.18.190 exactly' in r['legacy'], 'legacy'
for lang in ('en', 'sv', 'fr'):
    assert set(r['texts'][lang]) == set(r['texts']['en']), lang + ' texts'
spec = yaml.safe_load(open('openapi.yaml'))
p = spec['components']['schemas']['DispatchDocument']['properties']['reoffer']['properties']
assert p['as']['enum'] == r['asValues'] and p['waitSeconds']['maximum'] == 600 and p['othersFirst']['properties']['drivers']['maximum'] == 10, 'schema'
assert 'reoffer' not in spec['components']['schemas']['DispatchDocument'].get('required', []), 'optional'
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
assert r['note'] in md + ch, 'note'
assert md.count('\n') <= 1500, 'CONTRACT.md at most 1500 lines'
assert 'v0.18.190 (dispatch reoffer; Rule 21 / Rule 25: moved from CONTRACT.md word for word' in ch, 'CHANGELOG move line'
assert '\nv0.18.181 (job 0.18.177' in ch and '\nv0.18.181 (job 0.18.177' not in md, 'v0.18.181 note in CHANGELOG.md only'
assert 'the v0.18.181 note moved in v0.18.190' in md, 'pointer'
print('v0.18.190 dispatchReoffer ok')
