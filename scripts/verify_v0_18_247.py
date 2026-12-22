#!/usr/bin/env python3
# v0.18.247: card paid, the promotion discount with every method, the switch hold, failed card refunds, the same booked ride.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 247), 'version 0.18.247 or later'
for p, old in c['textsBefore0_18_247'].items():
    if p == 'note':
        continue
    o = c
    for k in p.split('.'):
        o = o[k]
    assert isinstance(o, str) and o.startswith(old) and o != old, p  # additive: the old sentence stays at the start
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.247 (CARD PAID' in md and len(md.split('\n')) <= 1500
y = yaml.safe_load(open('openapi.yaml'))
S, P = y['components']['schemas'], y['paths']
# Job 3: every method, the final R16, the version gate on 0.18.247, promotions off.
em = c['promotions']['everyMethod']
assert em['since'] == '0.18.247' and '0.18.247' in em['versionGate'] and set(em['rules']) == {f'R{n}' for n in range(1, 18)}
assert 'she pays the difference' in em['rules']['R16'] and 'no extra receipt line' in em['rules']['R16'] and 'OFF' in em['rules']['R17']
# Receipt and invoice.
assert {'cardPart', 'cardPaid', 'cardOpen'} <= set(S['Receipt']['properties'])
assert 'cardOpen: the ride\'s open card debt; absent while the card is only being charged.' in c['finish']['receipt']['fields247']
assert 'The app never works out the difference' in c['finish']['receipt']['fields247']
pay = S['RideInvoice']['properties']['payment']
assert {'asOf', 'balanceMinor', 'inCarMinor', 'cardPaidMinor', 'cardOpenMinor'} <= set(pay['properties']) and pay['required'] == ['method', 'paidByPromotionMinor', 'chargedMinor']
pdf = c['sellerDetails']['texts']['invoice']['pdf']
assert pdf['notPaidYet'] == {'sv': 'Inte betalt än', 'fr': 'Pas encore payé', 'en': 'Not paid yet'}
assert all('{date}' in v for v in pdf['paymentOn'].values()) and set(pdf['paymentOn']) == {'en', 'sv', 'fr'}
# The switch hold.
assert 'switchCardHold' in S['TripProjection']['properties'] and 'cardHoldShown' in S['UpdateTripRequest']['properties']
assert 'card_hold_changed' in c['cardPayments']['switchCardHoldShown']
# Failed card refunds: two admin calls.
g = P['/admin/refunds/card-failed']['get']
po = P['/admin/refunds/card-failed/{failureId}/let-rider-choose']['post']
assert g['x-permission'] == 'finance.read' and po['x-permission'] == 'payments.refund'
assert any(p.get('$ref', '').endswith('/IdempotencyKey') for p in po['parameters'])
assert set(S['CardRefundFailure']['required']) == {'failureId', 'tripId', 'riderId', 'amount', 'createdAt', 'canLetChoose'}
assert 'the admin looks in Stripe first' in c['cardPayments']['cardRefundFailedAdmin']['list']
# The same later ride: 200, anotherCar, the words; French never says "réservé(e)" for a booked ride.
assert '200' in P['/trips']['post']['responses'] and S['CreateTripRequest']['properties']['anotherCar']['type'] == 'boolean'
sb = c['bookLater']['sameBooked']
assert 'way to pay is not compared' in sb['rule'] and all(set(t) == {'en', 'sv', 'fr'} for t in sb['texts'].values())
assert not any('réserv' in t['fr'] for k, t in sb['texts'].items() if k != 'oneMore')
# Test data: no real first name, the reserved test number.
assert open('fixtures/sentry_scrub.json', encoding='utf-8').read().count('Alex') == 3
assert '+46701740699' in open('fixtures/bonus_campaigns.json').read()
# The guard of v0.18.246 stays: while appPaymentMethods.since is 0.18.229 nothing is ready.
_apm = c['appPaymentMethods']
assert _apm['since'] != '0.18.229' or all(r is False for v in _apm['ready'].values() for r in v.values())
print('v0.18.247 card paid: ok')
