#!/usr/bin/env python3
# v0.18.232 (owner 2026-12-22): a live search with no driver ends by itself; DispatchDocument.searchStopAfterMin per zone.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 232), 'version 0.18.232 or later'
X = c['dispatch']['searchStop']
assert (X['default'], X['min'], X['max']) == (15, 5, 120)
for w in ('expired', 'no fee', 'no_driver_found', 'withdrawn', 'card hold', 'wallet part', 'promotion part', 'ONE push'):
    assert w in X['end'], w
assert 'open or closed' in X['rule'] and 'exactly one of them' in X['accept'] and 'unchanged' in X['booked']
for w in ('the driver cancelled', 'the price was raised', 'the route was changed', 'an upgrade', 'Keep waiting', 'keeps the number it started with', 'uses 15 minutes'):
    assert w in X['clock'], w
assert X['noRules'] == 'A zone with no published dispatch rules: 10 minutes, the same end (endedAt, no_driver_found, one push).'
assert 'the admin warns' in X['nearbyStep']
N = c['noDriverNearby']
assert 'ends by itself' in N['liveNoEnd'] and 'has no end time any more' not in N['liveNoEnd']
assert N['liveNoEndBefore'].startswith('Replaced in v0.18.232') and 'has no end time any more' in N['liveNoEndBefore'], 'old rule kept (Rule 21)'
assert 'live rides keep searching' not in N['admin'] and 'searchStopAfterMin' in N['admin']
assert c['configDocs']['keptKeys']['dispatch'][:3] == ['radar.reaskAfterSeconds', 'exclusive.reaskAfterSeconds', 'searchStopAfterMin']  # v0.18.241 adds reoffer
T = c['riderTripPush']['texts']['no_driver_found']
assert set(T['title']) == set(T['body']) == {'sv', 'fr', 'en'}, 'the live ride words exist'
spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']
p = S['DispatchDocument']['properties']['searchStopAfterMin']
assert (p['type'], p['default'], p['minimum'], p['maximum']) == ('integer', 15, 5, 120) and 'searchStopAfterMin' not in S['DispatchDocument']['required']
assert 'searchStopAfterMin' in S['ConfigDraftUpdate']['properties']['removeKeys']['items']['enum']
assert 'no_driver_found' in S['SearchStep']['properties']['kind']['enum']
md, ch = open('CONTRACT.md', encoding='utf-8').read(), open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500
assert '\nv0.18.232 (SEARCH LIMIT' in md + ch and 'Live search has no end' not in md
_k = '\nv0.18.226 P1b (SELLER-DETAILS'
assert _k in ch and _k not in md and 'note moved in v0.18.232' in md
print('v0.18.232 search limit: ok')
