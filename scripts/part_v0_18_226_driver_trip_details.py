#!/usr/bin/env python3
# v0.18.226 P1c (DRIVER-TRIP-DETAILS, owner 2026-12-16): GET /driver/trips/{tripId}/details -> DriverTripDetails, the driver
# app's Trip details page and the waybill of one past trip (contract.json#driverTripDetails, openapi part 2346). Run by
# scripts/verify_v0_18_226.py. Fails before v0.18.226, passes here.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 226), 'version 0.18.226 or later'
D = c['driverTripDetails']
assert D['since'] == '0.18.226'
for k in ('note', 'endpoint', 'fields', 'summary', 'passengerPaid', 'addsUp', 'places', 'waybill', 'fleet', 'compat'):
    assert isinstance(D[k], str) and D[k], k
assert set(D['apps']) == {'server', 'driver', 'admin', 'rider'}
assert '404 not_found, reason trip_not_found' in D['endpoint'] and 'fleet owner' in D['endpoint']
assert 'passengerPaid - moveraKeepsNow + tip = driverTotal = earned' in D['addsUp']
assert 'never added again' in D['addsUp'] and 'no rule is decided' in D['places'] and 'never invents' in D['waybill']
# Every fare line code is in exactly one group; the driver-only codes are the contract's x-driver-only lines.
G = D['lineGroups']
codes = [x for g, xs in G.items() if g != 'unknown' for x in xs]
assert len(codes) == len(set(codes)), 'a code in two groups'
spec = yaml.safe_load(open('openapi.yaml'))
S, Pa = spec['components']['schemas'], spec['paths']
assert spec['info']['version'] == c['version'], 'openapi version'
assert sorted(codes) == sorted(S['FareLineCode']['enum']), 'lineGroups cover exactly FareLineCode'
assert sorted(G['driverOnly']) == sorted(S['FareLineCode']['x-driver-only'])
assert G['earlierFee'] == ['outstanding_fee'] and G['discount'] == ['discount'] and 'extras' in G['unknown']
op = Pa['/driver/trips/{tripId}/details']['get']
assert op['x-actor'] == ['driver'] and op['operationId'] == 'driverTripDetails'
assert op['responses']['200']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/DriverTripDetails'}
T = S['DriverTripDetails']
assert T['required'] == ['tripId', 'status', 'kind', 'booked', 'categoryId', 'createdAt', 'pickup', 'dropoff', 'stops', 'paymentMethod', 'cardNoCollect', 'summary', 'waybill']
for f in ('pickedUpAt', 'endedAt', 'durationSeconds', 'distanceMeters', 'end', 'cancellation', 'riderFirstName', 'guestName', 'acceptedAt'):
    assert f in T['properties'] and f not in T['required'], f + ' optional'
Su = S['DriverTripDetailsSummary']
assert Su['required'] == ['currency', 'earned', 'lines'] and Su['additionalProperties'] is False
for f in ('passengerPaid', 'moveraKeepsNow', 'tip', 'pickupPay', 'driverBonus', 'waiting', 'debtCollected', 'driverAdjustments', 'cashCollected', 'owedToMovera', 'base', 'extras', 'fare'):
    assert f in Su['properties'], f
assert S['DriverTripDetailsLine']['properties']['group']['enum'] == ['base', 'extras', 'discount', 'earlierFee', 'driverOnly']
W = S['DriverTripWaybill']
assert 'required' not in W and W['properties']['matchedVia']['enum'] == ['radar', 'exclusive', 'assigned', 'reservation', 'next_trip']
# The old read is unchanged (the old app is not affected).
assert '/driver/trips' in Pa and 'summary' not in json.dumps(S['DriverTripHistoryItem'])

# Reference: the adds-up rule on the mockup's trip (Comfort, 110,00 kr cash: base 95 + extras 15, Movera 27,50, no tip).
def adds(passenger, keeps, tip, total): return passenger - keeps + tip == total
assert adds(11000, 2750, 0, 8250) and not adds(11000, 2750, 2000, 8250)
t = open('CONTRACT.md', encoding='utf-8').read()
assert t.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.226 P1c (DRIVER-TRIP-DETAILS' in t
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert '\nv0.4.1 (additive): `DriverAppConfig.reservations`' in ch and '\nv0.4.1 (additive)' not in t, 'v0.4.1 note moved word for word'
assert t.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.226 driver trip details ok')
