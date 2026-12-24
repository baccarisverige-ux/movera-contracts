#!/usr/bin/env python3
"""v0.18.277 (owner 2026-12-24 22:50 UTC): a booked card ride may be changed to pay in the car by the rider until 2 hours
before pickup (L-BOOKED-CARD-TO-CASH), and a booked Apple Pay / Google Pay ride that gets dearer asks for a new wallet
sheet. Additive; X-Api-Version 0.5. Cards for later rides are NOT opened here (v0.18.278)."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 277), c['version']
P = c['cardPayments']
b = P['bookedToPayInCar']
for t in ('kind scheduled', '2 hours before pickup', 'same price', 'discount', 'pay in the car', 'payInCarUntil', 'payment_method_locked', 'rider_debt_above_max', 'rider_pays_in_car', 'payExtraInCar', 'Klarna', 'cardRenewal'):
    assert t in json.dumps(b, ensure_ascii=False), t
for k in ('rule', 'field', 'answers', 'money', 'driver', 'backToCard'):
    assert b[k], k
w = P['bookedDearerWallet']
for t in ('kind scheduled', 'paymentMethodId', 'wallet_no_higher_price', 'walletSheet:', 'old sheet', 'a ride now is unchanged', 'payment_action_required', 'nothing is held'):
    assert t in json.dumps(w, ensure_ascii=False), t
# The texts that were there stay word for word; the exception is added behind them.
for k in ('methodLocked', 'switchMethod', 'noCarOffer', 'switchLimit', 'routeChangeHold'):
    assert 'v0.18.277' in P[k], k
assert P['methodLocked'].startswith('Payment method after booking (owner 2026-12-14, final)') and 'cardPayments.bookedToPayInCar' in P['methodLocked']
assert 'cardPayments.bookedDearerWallet' in P['errors']['wallet_no_higher_price'] and 'cardPayments.bookedDearerWallet' in c['bookLater']['rider']['changeCardHold']
assert 'cardPayments.bookedToPayInCar' in c['finish']['paymentMethods']['booking'] and 'cardPayments.bookedToPayInCar' in c['debtModel']['maxRiderDebt']
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = o['components']['schemas']
u = S['TripProjection']['properties']['payInCarUntil']
assert (u['type'], u['format']) == ('string', 'date-time') and 'payInCarUntil' not in S['TripProjection'].get('required', [])
for n in ('RescheduleCommand', 'RaisePriceCommand', 'UpdateTripRequest'):
    assert 'v0.18.277' in S[n]['properties']['paymentMethodId']['description'] and 'paymentMethodId' not in S[n]['required'], n
pt = o['paths']['/trips/{tripId}']['patch']
assert 'bookedToPayInCar' in pt['description'] and 'rider_debt_above_max' in pt['responses']['409']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.277 (BOOKED CARD RIDE TO PAY IN THE CAR' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.277 booked card ride to pay in the car, a new wallet sheet for a dearer booked ride: ok')
