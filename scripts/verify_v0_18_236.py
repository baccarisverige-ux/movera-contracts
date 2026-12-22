#!/usr/bin/env python3
# v0.18.236 (plan job 21, owner 2026-12-22): the long-ride question (contract.json#longRide), off by default.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 236), 'version 0.18.236 or later'
L, D = c['longRide'], c['configDefaults']['longRide']
F, G = L['settings']['fields'], L['settings']['ranges']
assert D == {'mode': 'off', 'extraMinutes': 35, 'extraKm': 10, 'extraPercent': None, 'minDelayMinutes': 10, 'maxRaisePercent': 50, 'reminderMinutes': 3}
assert set(F) == set(D) and set(G) == set(D) - {'mode'} and L['settings']['values']['mode'] == ['off', 'measure', 'on']
assert G['maxRaisePercent'] == [1, 50] and 'above 50 can never be saved' in L['settings']['save'], 'hard ceiling 50 on save'
for k in ('extraMinutes', 'extraKm'):
    assert 'MORE than' in F[k] and 'not asked' in F[k], k
assert 'shows nothing' in L['note'] and 'nothing for the rider or the driver' in F['mode']
R = L['rule']
assert 'At most one question per ride' in R['once'] and 'booked ahead' in R['never'][0] and 'France' in R['never'][1] and 'whatever the reason' in R['when']
assert 'straight line' in R['known'] and 'blocks nothing and triggers nothing' in R['driverLeftRoute']
# The price rule on the example of the lawyer's question.
def final(agreed, top, real): return max(agreed, min(top, real))
assert (final(300, 450, 380), final(300, 450, 520), final(300, 450, 280)) == (380, 450, 300) and 'real 380 = pays 380; real 520 = pays 450; real 280 = pays 300' in L['price']['final']
assert len(L['openForOwner']) == 4 and 'Never a switch to pay in the car' in L['payment']['card']
for k, t in L['texts'].items():
    assert set(t) == {'en', 'sv', 'fr'} and all(t.values()), k
    assert len({x in t[l] for l in t for x in ('{max}',)}) == 1, k + ' placeholder in every language'
assert L['texts']['info'] == {'en': 'This ride is longer than planned', 'sv': 'Resan blir längre än planerat', 'fr': 'Ce trajet est plus long que prévu'}
assert 'unexpected' not in json.dumps(L['texts'])
assert 'answeredAt?, reasons }' in L['projection'] and 'without reasons' in L['projection']
assert 'minutes and percent are both time' in L['textRule'] and 'time' not in L['texts']['subtitleKm']['en'] and 'taking' not in L['texts']['titleKm']['en']
assert 'delay' in c['fareLines']['rider'] and 'delay' in c['sellerDetails']['invoice']['lineTypes'] and 'delay' in c['driverTripDetails']['lineGroups']['base']
assert 'longRide' in c['configDocs']['keptKeys']['driver_app_config']
Y = yaml.safe_load(open('openapi.yaml'))
S, P = Y['components']['schemas'], Y['paths']
s = S['LongRideSettings']['properties']
assert s['maxRaisePercent']['maximum'] == 50 and s['mode']['default'] == 'off' and s['extraPercent']['type'] == ['number', 'null']
assert 'longRide' in S['DriverAppConfig']['properties'] and 'longRide' not in S['DriverAppConfig'].get('required', []) and 'longRide' not in S['RiderAppConfig']['properties']
assert 'Rider and admin view' in S['TripLongRide']['properties']['reasons']['description'] and 'reasons' not in S['TripLongRide']['required']
assert 'longRide' in S['TripProjection']['properties'] and 'longRide' not in S['TripProjection']['required'] and 'enum' not in S['TripLongRide']['properties']['state']
assert 'post' in P['/trips/{tripId}/long-ride/answer'] and 'get' in P['/admin/long-rides']
md, ch = open('CONTRACT.md', encoding='utf-8').read(), open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.236 (LONG RIDE' in md + ch
_k = '\nv0.18.229 (P2b payment screens'
assert _k in ch and _k not in md and 'note moved in v0.18.236' in md
print('v0.18.236 long ride: ok')
