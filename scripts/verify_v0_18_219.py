#!/usr/bin/env python3
# v0.18.219 (offers to a driver with an old position; owner chose both A and B): DispatchDocument.exclusive.
# oldPositionSeconds (5-30, default 8) and the ranking rule (similarKm 0.5), contract.json#oldPositionOffers,
# fixtures/old_position_offers.json, openapi part 2220. Fails on main, passes here.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 219), 'version 0.18.219 or later'
O = c['oldPositionOffers']
assert O['since'] == '0.18.219' and O['defaultSeconds'] == 8 and O['rangeSeconds'] == [5, 30] and O['similarKm'] == 0.5
for k in ('note', 'oldPosition', 'timeout', 'setting', 'ranking', 'unchanged', 'admin', 'driverApp', 'riderApp'):
    assert isinstance(O[k], str) and O[k], k
assert c['configDefaults']['oldPositionSeconds'] == 8 and c['staleFix']['freshSeconds'] == 300
assert 'exclusive.oldPositionSeconds' not in c['configDocs']['keptKeys']['dispatch'], 'owned by the admin Dispatch page'

fx = json.load(open(O['cases']))
assert fx['similarKm'] == O['similarKm']
def demote(ranked, similar):
    # A reference implementation of contract.json#oldPositionOffers.ranking.
    key = []
    for n, r in enumerate(ranked):
        at = n
        if r.get('oldPosition'):
            for m, f in enumerate(ranked):
                if m > n and not f.get('oldPosition') and not f.get('out') and f['km'] <= r['km'] + similar:
                    at = max(at, m)
        key.append((at, 1 if at != n else 0, n))
    return [ranked[k[2]]['id'] for k in sorted(key)]
assert len(fx['ranking']) >= 8
for k in fx['ranking']:
    assert demote(k['ranked'], fx['similarKm']) == k['order'], k['name']
def seconds(k):
    v = k['oldPositionSeconds']
    s = v if isinstance(v, int) and O['rangeSeconds'][0] <= v <= O['rangeSeconds'][1] else O['defaultSeconds']
    return min(s, k['exclusiveSeconds']) if k['oldPosition'] else k['exclusiveSeconds']
assert len(fx['timeout']) >= 6
for k in fx['timeout']:
    assert seconds(k) == k['offerSeconds'], k['name']

spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']
p = S['DispatchModeRules']['properties']['oldPositionSeconds']
assert (p['type'], p['minimum'], p['maximum'], p['default']) == ('integer', 5, 30, 8) and 'exclusive only' in p['description']
assert 'oldPositionSeconds' not in S['DispatchModeRules'].get('required', [])
assert 'similarKm' in S['DispatchDocument']['description'] and 'oldPositionSeconds' in json.dumps(S['Offer']['properties']['expiresAt'])
sample = json.load(open('fixtures/config/dispatch_document.json'))
assert 'oldPositionSeconds' not in sample['exclusive'], 'the sample document is unchanged (missing = 8)'

md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.219 (offers to a driver with an old position' in md + ch
assert '\nv0.18.204 (live pickup ETA' not in md and '\nv0.18.204 (live pickup ETA' in ch, 'the v0.18.204 note moved word for word'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.219 ok')
