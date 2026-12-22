#!/usr/bin/env python3
"""v0.18.241 (dispatch: coming back to a driver; owner 2026-11-30 "Yes, build"): contract.json#dispatchReoffer, the
DispatchDocument.reoffer schema (openapi part 2520), the CONTRACT.md note and the v0.18.234 note moved word for word to
CHANGELOG.md (Rule 21 / Rule 25). Run by scripts/verify.sh from the repository root (own file, Rule 25)."""
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 241), 'version 0.18.241 or later'
r = c['dispatchReoffer']
assert r['since'] == '0.18.241', 'since'
d = r['defaults']
assert d == {'afterExclusive': True, 'afterRadar': True, 'as': 'either', 'othersFirst': {'on': False, 'drivers': 2}, 'waitSeconds': 0}, 'defaults = today'
assert r['asValues'] == ['either', 'exclusive', 'radar'], 'as values'
assert r['ranges'] == {'othersFirstDrivers': [1, 10], 'waitSeconds': [0, 600]}, 'ranges'
for k in ('note', 'rule', 'legacy', 'server', 'admin', 'driver', 'rider'):
    assert isinstance(r[k], str) and r[k], k
assert 'reaskLimit reached' in r['rule'] and 'wins always' in r['rule'], 'limit wins'
assert 'A zone without reoffer behaves exactly as before v0.18.241' in r['legacy'], 'legacy'
for lang in ('en', 'sv', 'fr'):
    assert set(r['texts'][lang]) == set(r['texts']['en']), lang + ' texts'
spec = yaml.safe_load(open('openapi.yaml'))
p = spec['components']['schemas']['DispatchDocument']['properties']['reoffer']['properties']
assert p['as']['enum'] == r['asValues'] and p['waitSeconds']['maximum'] == 600 and p['othersFirst']['properties']['drivers']['maximum'] == 10, 'schema'
assert 'reoffer' not in spec['components']['schemas']['DispatchDocument'].get('required', []), 'optional'
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
for w in ('AFTER his last no (or after his last offer ran out)', 'asked at the same moment as he was do not count', 'the number needed falls one by one until somebody can be asked; waitSeconds still applies', 'The search limit always wins too'):
    assert w in r['rule'], w
assert '400 invalid_request' in r['save'] and 'reoffer' in c['configDocs']['keptKeys']['dispatch'] and 'reoffer' in spec['components']['schemas']['ConfigDraftUpdate']['properties']['removeKeys']['items']['enum'], 'refused; kept key'
assert 'v0.18.190' not in r['rule'] + r['legacy']
assert md.count('\n') <= 1500 and '\nv0.18.241 (COMING BACK TO A DRIVER' in md + ch
_k = '\nv0.18.234 (SMALL REST'
assert _k in ch and _k not in md and 'note moved in v0.18.241' in md
print('v0.18.241 coming back to a driver: ok')
