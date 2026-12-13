#!/usr/bin/env python3
# v0.18.222 (PICKUP-LOCK; owner 2026-12-13 "pickup moved within 300 m keeps the same price", a move into another price area is
# re-priced): QuoteRequest.lockFromQuoteId -> Quote.priceLock, PricingDocument.pickupLock.meters (0-1000, default 300, 0 = off),
# the same price area = the same open zone + the same airport membership at the pickup, distance from the ROOT, the root's
# expiry, no routePolyline on a locked quote; the existing quote rules of POST /trips written down
# (contract.json#pickupLock, fixtures/pickup_lock.json, openapi part 2300). Fails on main, passes here.
import json, math, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 222), 'version 0.18.222 or later'
P = c['pickupLock']
assert P['since'] == '0.18.222' and P['meterRange'] == {'min': 0, 'max': 1000, 'default': 300} and c['configDefaults']['pickupLock'] == {'meters': 300}
for k in ('note', 'setting', 'request', 'root', 'priceArea', 'locked', 'lowerPrice', 'notLocked', 'routing', 'booking', 'riderApp', 'driver', 'admin', 'later'):
    assert isinstance(P[k], str) and P[k], k
assert len(P['conditions']) == 4 and 'haversine' in P['conditions'][2] and 'airport' in P['conditions'][3]
assert 'not in pricingHistory.restoreKeeps' in P['setting'] and 'meters 0 = off' in P['setting'] and 'booking.maxPickupMoveMeters' in P['setting']
assert 'no routing call' in P['priceArea'] and 'MAY skip routing' in P['routing'] and 'never a refusal' in P['notLocked']
assert "ROOT's expiresAt" in P['locked'] and 'routePolyline is NOT sent' in P['locked'] and 'unchanged and strict' in P['booking']
assert 'not affected' in P['driver'] and 'no RiderAppConfig change' in P['riderApp'] and 'keeps the same price' in P['lowerPrice']
Q = P['quoteRules']
assert '300 seconds' in Q['lifetime'] and 'single use' in Q['lifetime'] and '1e-7' in Q['exactMatch']
assert list(Q['reasons']) == ['quote_not_found', 'quote_used', 'quote_expired', 'quote_mismatch']
assert Q['reasons']['quote_not_found'].startswith('404 not_found') and Q['reasons']['quote_used'].startswith('409 conflict') and Q['reasons']['quote_expired'].startswith('409 conflict')
for r in Q['reasons']:
    assert r in c['errors']['reason'], r

spec = yaml.safe_load(open('openapi.yaml'))
S, Pa = spec['components']['schemas'], spec['paths']
assert S['QuoteRequest']['properties']['lockFromQuoteId']['allOf'] == [{'$ref': '#/components/schemas/Id'}] and 'lockFromQuoteId' not in S['QuoteRequest']['required']
assert S['Quote']['properties']['priceLock']['allOf'] == [{'$ref': '#/components/schemas/PriceLock'}] and 'priceLock' not in S['Quote']['required']
pl = S['PriceLock']
assert pl['required'] == ['rootQuoteId', 'meters', 'maxMeters'] and pl['additionalProperties'] is False and pl['properties']['meters']['maximum'] == 1000
m = S['PricingDocument']['properties']['pickupLock']['properties']['meters']
assert (m['minimum'], m['maximum'], m['default']) == (0, 1000, 300) and 'pickupLock' not in S['PricingDocument']['required']
assert 'locked quote' in S['Quote']['properties']['routePolyline']['description']
assert 'quote_expired' in Pa['/trips']['post']['description'] and '1e-7' in Pa['/trips']['post']['description'] and 'lockFromQuoteId' in Pa['/quotes']['post']['description']
assert 'pickupLock' not in S['RiderAppConfig']['properties'] and 'priceLock' not in S['CreateTripRequest']['properties'], 'no app config, booking unchanged'

# Reference: the lock decision.
def hav(a, b):
    p1, p2 = math.radians(a['lat']), math.radians(b['lat']); dp = p2 - p1; dl = math.radians(b['lng'] - a['lng'])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(h))
same = lambda a, b: abs(a['lat'] - b['lat']) < 1e-7 and abs(a['lng'] - b['lng']) < 1e-7
fx = json.load(open('fixtures/pickup_lock.json'))
root = fx['root']
def decide(case):
    r = case['request']
    meters_max = case.get('pricingPickupLockMeters', root['pricingPickupLockMeters'])
    if not r['zoneOpen']: return {'locked': False, 'why': 'zone', 'today': True}
    if meters_max == 0: return {'locked': False, 'why': 'off'}
    lid = r['lockFromQuoteId']
    if lid != root['quoteId'] and not (case.get('chain') and case['chain']['quoteId'] == lid and case['chain']['rootQuoteId'] == root['quoteId']):
        return {'locked': False, 'why': 'root'}
    if r['riderId'] != root['riderId'] or case.get('rootUsed') or r['at'] >= root['expiresAt']:
        return {'locked': False, 'why': 'root'}
    if root['categoryId'] not in r['categoryIds'] or r['kind'] != root['kind'] or not same(r['dropoff'], root['dropoff']) or len(r['stops']) != len(root['stops']):
        return {'locked': False, 'why': 'route'}
    d = hav(root['pickup'], r['pickup'])  # always from the ROOT
    if d > meters_max: return {'locked': False, 'why': 'distance'}
    if r['zoneId'] != root['zoneId']: return {'locked': False, 'why': 'zone'}
    if r['pickupInAirportZone'] != root['pickupInAirportZone']: return {'locked': False, 'why': 'airport'}
    return {'locked': True, 'meters': round(d), 'totalMinor': root['total']['amountMinor'], 'expiresAt': root['expiresAt'], 'routePolyline': False, 'tripSeconds': root['tripSeconds']}
for case in fx['cases']:
    got, want = decide(case), case['expect']
    assert got['locked'] == want['locked'] and got.get('why') == want.get('why'), (case['name'], got)
    if got['locked']:
        for k in ('meters', 'totalMinor', 'expiresAt', 'routePolyline', 'tripSeconds'):
            assert got[k] == want[k], (case['name'], k, got[k])
        assert got['meters'] <= root['pricingPickupLockMeters']
    elif 'totalMinor' in want:
        assert want['totalMinor'] == case['request']['freshTotalMinor'], case['name']
names = {x['name'] for x in fx['cases']}
assert {'lower_fresh_price_keeps_root', 'into_airport_zone_at_200m', 'other_zone_at_120m', 'chain_measured_from_root', 'lock_off_meters_0'} <= names
low = next(x for x in fx['cases'] if x['name'] == 'lower_fresh_price_keeps_root')
assert low['request']['freshTotalMinor'] < root['total']['amountMinor'] and low['expect']['totalMinor'] == root['total']['amountMinor']
ch = next(x for x in fx['cases'] if x['name'] == 'chain_measured_from_root')
assert hav(ch['chain']['pickup'], ch['request']['pickup']) <= 300 < hav(root['pickup'], ch['request']['pickup']), 'each step short, total long'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.222 (pickup lock' in md + open('CHANGELOG.md', encoding='utf-8').read()
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('verify_v0_18_222: pickup lock + quote rules ok')
