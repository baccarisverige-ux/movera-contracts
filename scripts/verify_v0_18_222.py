#!/usr/bin/env python3
# v0.18.222 (PICKUP-LOCK; owner 2026-12-13 "pickup moved within 300 m keeps the same price", a move into another price area is
# re-priced, "Lower price but 300 m circle"): QuoteRequest.lockFromQuoteId -> Quote.priceLock { result kept | lowered };
# POST /quotes always prices the new pickup and, when the root is valid, the route is the same, the pin stays within
# PricingDocument.pickupLock.meters of the ROOT's pickup and in the same price area (same open zone + same airport
# membership), the rider pays the lower of root and fresh per category (riderPays = total - discount; a tie is kept);
# the existing quote rules of POST /trips written down (contract.json#pickupLock, fixtures/pickup_lock.json, openapi
# part 2300). Fails on main, passes here.
import json, math, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 222), 'version 0.18.222 or later'
P = c['pickupLock']
assert P['since'] == '0.18.222' and P['meterRange'] == {'min': 0, 'max': 1000, 'default': 300} and c['configDefaults']['pickupLock'] == {'meters': 300}
for k in ('note', 'setting', 'request', 'root', 'priceArea', 'compare', 'kept', 'lowered', 'priceLockShape', 'lowerPrice', 'promotion', 'notLocked', 'routing', 'booking', 'riderApp', 'driver', 'admin', 'later'):
    assert isinstance(P[k], str) and P[k], k
assert len(P['conditions']) == 4 and 'haversine' in P['conditions'][2] and 'airport' in P['conditions'][3]
assert 'not in pricingHistory.restoreKeeps' in P['setting'] and 'meters 0 = off' in P['setting'] and 'booking.maxPickupMoveMeters' in P['setting']
assert 'no routing call' in P['priceArea'] and 'any new price that depends on the pickup position joins this list' in P['priceArea']
assert 'riderPays = total - appliedDiscount.amount' in P['compare'] and 'a tie included' in P['compare'] and 'kept' in P['compare'] and 'lowered' in P['compare']
assert "expiresAt is the ROOT's" in P['kept'] and 'FRESH ones' in P['kept'] and "describe the root's distance and time" in P['kept'] and 'frozen with the root' in P['kept']
assert 'exactly as priced' in P['lowered'] and 'never a mix' in P['lowered'] and '300 s' in P['lowered']
assert 'lower of the root price and the fresh price' in P['lowerPrice'] and 'never charged' in P['lowerPrice']
assert 'discount_not_available' in P['promotion'] and 'never the root\'s lines with a fresh discount' in P['promotion']
assert 'one routing call' in P['routing'] and 'MAY skip' not in json.dumps(P), 'the fresh price is always worked out'
assert 'never a refusal' in P['notLocked'] and 'circle.booking' in P['booking'] and 'not marked used' in P['booking']
assert 'not affected' in P['driver'] and 'no RiderAppConfig change' in P['riderApp']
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
assert pl['required'] == ['rootQuoteId', 'meters', 'maxMeters', 'result'] and pl['additionalProperties'] is False and pl['properties']['result']['enum'] == ['kept', 'lowered']
m = S['PricingDocument']['properties']['pickupLock']['properties']['meters']
assert (m['minimum'], m['maximum'], m['default']) == (0, 1000, 300) and 'pickupLock' not in S['PricingDocument']['required']
assert 'locked quote' not in S['Quote']['properties']['routePolyline']['description'], 'a kept quote has its fresh route'
assert 'quote_expired' in Pa['/trips']['post']['description'] and '1e-7' in Pa['/trips']['post']['description'] and 'lockFromQuoteId' in Pa['/quotes']['post']['description']
assert 'pickupLock' not in S['RiderAppConfig']['properties'] and 'priceLock' not in S['CreateTripRequest']['properties'], 'no app config, booking unchanged'

# Reference: the lock decision per category.
def hav(a, b):
    p1, p2 = math.radians(a['lat']), math.radians(b['lat']); dp = p2 - p1; dl = math.radians(b['lng'] - a['lng'])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(h))
same = lambda a, b: abs(a['lat'] - b['lat']) < 1e-7 and abs(a['lng'] - b['lng']) < 1e-7
fx = json.load(open('fixtures/pickup_lock.json'))
root = fx['root']
pays = lambda q: q['totalMinor'] - q['discountMinor']
def why_not(case):
    r = case['request']
    if not r['zoneOpen']: return 'zone'
    if case.get('pricingPickupLockMeters', root['pricingPickupLockMeters']) == 0: return 'off'
    lid = r['lockFromQuoteId']
    ch = case.get('chain')
    if lid not in root['batch'] and not (ch and ch['quoteId'] == lid and ch['rootQuoteId'] == root['quoteId']): return 'root'
    if r['riderId'] != root['riderId'] or case.get('rootUsed') or r['at'] >= root['expiresAt']: return 'root'
    if r['kind'] != root['kind'] or not same(r['dropoff'], root['dropoff']) or len(r['stops']) != len(root['stops']): return 'route'
    if hav(root['pickup'], r['pickup']) > root['pricingPickupLockMeters']: return 'distance'  # always from the ROOT
    if r['zoneId'] != root['zoneId']: return 'zone'
    if r['pickupInAirportZone'] != root['pickupInAirportZone']: return 'airport'
    return None
def decide(case):
    r = case['request']
    w = why_not(case)
    out = {}
    for cat, fresh in r['fresh'].items():
        if w is not None: out[cat] = {'result': None, 'why': w}; continue
        if cat not in root['categories']: out[cat] = {'result': None, 'why': 'category_not_in_root'}; continue
        rq = root['categories'][cat]
        base = {'rootQuoteId': root['quoteId'], 'meters': round(hav(root['pickup'], r['pickup'])), 'route': 'fresh'}
        if pays(rq) <= pays(fresh):
            out[cat] = {**base, 'result': 'kept', 'totalMinor': rq['totalMinor'], 'discountMinor': rq['discountMinor'], 'expiresAt': root['expiresAt']}
        else:
            out[cat] = {**base, 'result': 'lowered', 'totalMinor': fresh['totalMinor'], 'discountMinor': fresh['discountMinor'], 'expiresAt': fx['freshExpiresAt']}
    return out
for case in fx['cases']:
    got = decide(case)
    assert set(got) == set(case['expect']), (case['name'], got)
    for cat, want in case['expect'].items():
        g = got[cat]
        for k, v in want.items():
            if k == 'today': continue
            assert g.get(k) == v, (case['name'], cat, k, g.get(k), v)
        if g['result'] is not None:
            assert g['meters'] <= root['pricingPickupLockMeters'] and pays(g) <= pays(case['request']['fresh'][cat]), 'never more than fresh'
            assert pays(g) <= pays(root['categories'][cat]), 'never more than the root'
names = {x['name'] for x in fx['cases']}
assert {'fresh_higher_kept', 'fresh_lower_lowered', 'tie_kept', 'lower_only_by_new_promotion_lowered', 'meters_0_identical_to_today',
        'chain_far_from_root_fresh', 'into_airport_zone_fresh', 'other_zone_fresh', 'foreign_root_fresh'} <= names
ch = next(x for x in fx['cases'] if x['name'] == 'chain_far_from_root_fresh')
assert hav(ch['chain']['pickup'], ch['request']['pickup']) <= 300 < hav(root['pickup'], ch['request']['pickup']), 'each step short, total long'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.222 (pickup lock' in md + open('CHANGELOG.md', encoding='utf-8').read()
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('verify_v0_18_222: pickup lock (kept / lowered) + quote rules ok')
# Fable GO on ac7b2bb, two edits: the admin label follows lower-of-two; the lock never outlives the root's 300 s; default ON.
assert 'Set pickup circle: price kept, no new lookup within X m' in P['admin'] and 'Set pickup circle: price kept, no new lookup within X m' in P['setting'] and 'price kept within' not in json.dumps(P)
assert 'never outlives 300 s' in P['kept'] and '409 quote_expired' in P['kept'] and 'ON in every country' in P['setting']
print('verify_v0_18_222: admin label + expiry sentence + default on ok')
# Admin builder: the server always serves pickupLock to the admin (default 300 when never saved); a save without it writes nothing.
assert 'ALWAYS returns pickupLock' in P['adminRead'] and 'never sends it otherwise' in P['adminRead'] and 'pickupLock' in c['configDocs']['keptKeys']['pricing']
assert 'ALWAYS returns pickupLock' in S['PricingDocument']['properties']['pickupLock']['description']
for case in fx['adminRead']['cases']:
    stored = case['stored']
    if 'save' in case:
        stored = case['save'] if case['save'] is not None else stored  # kept key: a save without it leaves the stored value
        assert stored == case['storedAfter'], case['name']
    served = stored if stored is not None else {'meters': P['meterRange']['default']}
    assert served == case['served'], case['name']
print('verify_v0_18_222: admin always served pickupLock, kept on a save without it ok')
# Owner-side decision 2026-12-13: the radius falls back per key (own -> country standard -> 300), at the root's time;
# the admin is served pickupLock.source (own | standard | default), never stored, dropped from a PUT.
Rd = P['radius']
assert Rd['order'] == ['own', 'standard', 'default'] and "at the ROOT quote's time" in Rd['rule'] and 'removeKeys ["pickupLock"]' in Rd['useStandard']
assert 'radius.rule' in P['conditions'][2] and 'source' in P['adminRead'] and 'dropped before the document is saved' in P['adminRead']
src = S['PricingDocument']['properties']['pickupLock']['properties']['source']
assert src['enum'] == ['own', 'standard', 'default'] and src.get('readOnly') is True and 'source' not in S['PricingDocument']['properties']['pickupLock']['required']
def resolve(zone, standard, scope='zone'):
    own = standard if scope == 'standard' else zone
    if own is not None: return own['meters'], 'own'
    if scope == 'zone' and standard is not None: return standard['meters'], 'standard'
    return P['meterRange']['default'], 'default'
for case in fx['radius']['cases']:
    zone = case['zone']
    if 'save' in case:
        sv = case['save']
        if 'removeKeys' in sv and 'pickupLock' in sv['removeKeys']: zone = None
        elif 'pickupLock' in sv: zone = {k: v for k, v in sv['pickupLock'].items() if k != 'source'}  # source dropped, never stored
        assert zone == case['zoneAfter'], case['name']
    assert resolve(zone, case['standard'], case.get('scope', 'zone')) == (case['meters'], case['source']), case['name']
print('verify_v0_18_222: radius fallback own -> standard -> default, source served only ok')
# Server builder + merge session 2026-12-13: Restore of a version without pickupLock removes it (then the fallback applies).
assert 'a Restore of a version without it removes it' in P['setting'] and P['radius']['restore'] in c['configDocs']['keptKeys']['pricingNote']
print('verify_v0_18_222: restore removes a key the old version lacks ok')
# Owner order 2026-12-14 (PICKUP-CIRCLE-300): a circle on Set pickup; inside it no quote, no Google call, the price kept;
# POST /trips books the same quote at a pin moved within its circle in the same price area; else quote_mismatch + details.
Ci = P['circle']
assert Ci['since'] == '0.18.222' and 'It only make a call after 300 meters' in Ci['order']
for k in ('note', 'quoteField', 'riderApp', 'booking', 'money', 'expiry', 'driver', 'admin'):
    assert isinstance(Ci[k], str) and Ci[k], k
assert 'no POST /quotes, no reverse geocode' in Ci['riderApp'] and 'visible circle' in Ci['riderApp'] and 'new centre' in Ci['riderAppBefore']
assert 'centre does not move' in Ci['riderApp'] and 'stays around the first pickup point' in Ci['note'] and 'new circle' in Ci['noteBefore']  # owner 2026-12-14 final
assert 'never more' in Ci['booking'] and 'Trip.pickup = the request' in Ci['booking'] and 'ROOT pickup' in Ci['booking']
assert 'final pin' in P['driver'] and 'not affected' in P['driver']
qf = S['Quote']['properties']['pickupLockMeters']
assert (qf['type'], qf['minimum'], qf['maximum']) == ('integer', 0, 1000) and 'pickupLockMeters' not in S['Quote']['required']
assert 'pickupLock:distance' in c['errors']['reason'] and 'pickupLock.circle' in Pa['/trips']['post']['description']
cf = fx['circle']
qq = cf['quote']
def circle_booking(case):
    meters = case.get('pickupLockMeters', qq['pickupLockMeters'])
    if same(qq['pickup'], case['pin']): return {'booking': 'booked'}
    if meters == 0: return {'booking': 'quote_mismatch', 'details': ['pickupLock:off']}
    if hav(qq['pickup'], case['pin']) > meters: return {'booking': 'quote_mismatch', 'details': ['pickupLock:distance']}
    if case['zoneId'] != qq['zoneId']: return {'booking': 'quote_mismatch', 'details': ['pickupLock:zone']}
    if case['pickupInAirportZone'] != qq['pickupInAirportZone']: return {'booking': 'quote_mismatch', 'details': ['pickupLock:airport']}
    return {'booking': 'booked'}
def circle_app(case):
    meters = case.get('pickupLockMeters', qq['pickupLockMeters'])
    inside = meters > 0 and hav(qq['pickup'], case['pin']) <= meters
    return {'quoteCalls': 0 if inside else 1, 'geocodeCalls': 0 if inside else 1}
for case in cf['cases']:
    got = circle_booking(case)
    for k, v in got.items():
        assert case['expect'][k] == v, (case['name'], k, v)
    if got['booking'] == 'booked':
        assert case['expect']['totalMinor'] == qq['totalMinor'] and case['expect']['tripPickup'] == 'pin', case['name']
    assert circle_app(case) == case['app'], case['name']
assert {'inside_100m_booked_same_price', 'outside_400m_quote_mismatch', 'inside_other_zone_quote_mismatch', 'inside_into_airport_quote_mismatch', 'meters_0_off_quote_mismatch'} <= {x['name'] for x in cf['cases']}
print('verify_v0_18_222: set pickup circle (no call inside, same quote booked at the final pin) ok')
