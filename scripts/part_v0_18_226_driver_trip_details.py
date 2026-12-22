#!/usr/bin/env python3
# v0.18.226 P1c (DRIVER-TRIP-DETAILS, owner 2026-12-16): GET /driver/trips/{tripId}/details -> DriverTripDetails, the driver
# app's Trip details page and the waybill of one past trip (contract.json#driverTripDetails, openapi part 2346). Run by
# scripts/verify_v0_18_226.py. Fails before v0.18.226, passes here.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 226), 'version 0.18.226 or later'
D = c['driverTripDetails']
assert D['since'] == '0.18.226'
for k in ('note', 'endpoint', 'fields', 'summary', 'passengerPaid', 'moveraCommission', 'addsUp', 'places', 'waybill', 'fleet', 'compat'):
    assert isinstance(D[k], str) and D[k], k
assert set(D['apps']) == {'server', 'driver', 'admin', 'rider'}
assert '404 not_found, reason trip_not_found' in D['endpoint'] and 'fleet owner' in D['endpoint']
assert 'need NOT add up' in D['addsUp'] and 'earnings + tip = driverTotal = earned' in D['addsUp'] and 'moveraFeeShown' not in json.dumps(D)
assert 'fare - debtCollected - driverEarnings' in D['moveraCommission'] and 'clamped at 0' in D['moveraCommission']
assert 'not shown as rows' in D['addsUp'] and 'WITHOUT its house number' in D['places'] and 'maskPathForDriver' in D['places'] and 'no line under 300 m' in D['places'] and '3 decimals' in D['places'] and 'never invents' in D['waybill'] and 'FULL address text' in D['waybill']
assert 'only when pickedUp' in D['waybill'] and 'callOpenUntil' in D['fields'] and 'tip EXCLUDED' in D['summary']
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
assert T['required'] == ['tripId', 'status', 'kind', 'booked', 'categoryId', 'createdAt', 'pickedUp', 'pickup', 'dropoff', 'stops', 'paymentMethod', 'cardNoCollect', 'summary']
for f in ('pickedUpAt', 'endedAt', 'durationSeconds', 'distanceMeters', 'end', 'cancellation', 'riderFirstName', 'guestName', 'acceptedAt', 'callOpenUntil', 'rideCheck', 'waybill'):
    assert f in T['properties'] and f not in T['required'], f + ' optional'
Su = S['DriverTripDetailsSummary']
assert Su['required'] == ['currency', 'earnings', 'earned', 'lines'] and Su['additionalProperties'] is False
for f in ('passengerPaid', 'moveraCommission', 'cancelFee', 'moveraKeepsNow', 'tip', 'pickupPay', 'driverBonus', 'waiting', 'debtCollected', 'driverAdjustments', 'cashCollected', 'owedToMovera', 'base', 'extras', 'fare'):
    assert f in Su['properties'], f
assert S['DriverTripDetailsLine']['properties']['group']['enum'] == ['base', 'extras', 'discount', 'earlierFee', 'driverOnly']
W = S['DriverTripWaybill']
assert S['DriverTripWaybillPlace']['properties'] == {'address': {'type': 'string', 'maxLength': 512}} and S['DriverTripWaybillPlace']['additionalProperties'] is False
assert 'trip_not_ended' in D['endpoint'] and 'never the free-text note' in D['fields'] and 'NOT shown on the page' in D['summary']
assert W['required'] == ['pickup', 'dropoff', 'stops'] and W['properties']['matchedVia']['enum'] == ['radar', 'exclusive', 'assigned', 'reservation', 'next_trip']
# The driver's /path is masked (contract.json#tripPath, cleared by Fable P1 2026-12-16); the note is unchanged.
TP = c['tripPath']
assert TP['driven'].endswith("For the trip's driver (v0.18.226, contract.json#driverTripDetails.places): the pins rounded to 3 decimals and the line without its first and last ~150 m; no line under 300 m.")
assert TP['planned'].endswith(" (for the trip's driver: masked as in driven).") and 'driver' not in TP['note'].split('own driver')[1]
# The old read is unchanged (the old app is not affected).
assert '/driver/trips' in Pa and 'summary' not in json.dumps(S['DriverTripHistoryItem'])

assert 'moveraFeeShown' not in Su['properties']
TPm = S['TripProjection']['properties']['moveraCommission']
assert TPm['allOf'] == [{'$ref': '#/components/schemas/Money'}] and 'moveraCommission' not in S['TripProjection'].get('required', [])
assert 'TripProjection.moveraCommission' in D['moveraCommission'] and 'falling back to moveraKeepsNow' in D['moveraCommission'] and 'moveraKeepsNow keeps its meaning' in D['moveraCommission']
# Reference: Movera's commission on the owner's cases (fare, earlier fee, trip earnings -> commission, never negative).
def commission(fare, debt, earnings): return max(0, fare - debt - earnings)
assert commission(11000, 0, 8250) == 2750 and commission(10000, 0, 8000) == 2000 and commission(30000, 5000, 20000) == 5000
assert commission(9500, 0, 6922) == 2578 and commission(5000, 0, 6000) == 0
t = open('CONTRACT.md', encoding='utf-8').read()
assert t.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.226 P1c (DRIVER-TRIP-DETAILS' in t + open('CHANGELOG.md', encoding='utf-8').read()  # v0.18.233 moved the note to CHANGELOG.md
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert '\nv0.4.2: owner decision 1, the `reservations.leaveNow` switch is removed.' in ch and '\nv0.4.2: owner decision 1' not in t, 'v0.4.2 note moved word for word'
assert 'the v0.4.2 note moved in v0.18.226' in t and 'moved in v0.18.226 (P1c)' in ch
assert t.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.226 driver trip details ok')
# Admin (owner 2026-12-17, option A, cleared by Fable P1): the live trip page shows the real fee next to the net row.
assert "the admin live trip page (the Money card and 'Who gets what') shows TripProjection.moveraCommission on a paid ride as its own row 'Moveras avgift'" in D['moveraCommission']
assert "under the label 'Movera behåller nu'" in D['moveraCommission'] and 'keeps the single moveraKeepsNow row' in D['moveraCommission']
assert 'For the admin live trip page this REPLACES the one-number rule of moneyBase.commissionRow.admin' in D['moveraCommission']
