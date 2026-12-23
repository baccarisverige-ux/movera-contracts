#!/usr/bin/env python3
# v0.18.254: who a payout is paid to (L-COMPANY-PAY) and the split of a mixed week (L-COMPANY-MIXED-WEEK); H's plan, REPORT-H 05:05.
import json, yaml
c = json.load(open('contract.json'))
md = open('CONTRACT.md', encoding='utf-8').read()
api = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = api['components']['schemas']
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 254)
assert '\nv0.18.254 (' in md
cp = c['companyPay']
for k in ('note', 'payee', 'stamp', 'split', 'companyPayout', 'memberView', 'ownerView', 'admin', 'sending', 'waiting', 'neverTouched', 'words', 'questions'):
    assert k in cp, k
assert 'companyPayouts.send' in cp['sending'] and 'OFF' in cp['sending'] and 'owner' in cp['sending']
assert 'holds_own_money' in cp['split'] and 'stays' in cp['split']
assert 'texts.paidTo' in cp['words'] and '{company} = payee.name' in cp['words']
p = S['PayoutPayee']
assert p['required'] == ['kind', 'name'] and p['properties']['kind']['enum'] == ['driver', 'company']
assert 'fleetId' in p['properties']
P = S['Payout']['properties']
assert P['payee']['allOf'][0]['$ref'].endswith('/PayoutPayee')
assert 'payee' not in S['Payout']['required'] and 'memberLines' not in S['Payout']['required']
m = S['PayoutMemberLine']
assert set(m['required']) == {'driverId', 'driverName', 'amount', 'tripCount'}
assert P['memberLines']['items']['$ref'].endswith('/PayoutMemberLine')
print('v0.18.254 company pay: ok')
# L-REFUND-GIVEN-BY-HAND (session F's text, REPORT-F ed45977d): a failed card refund given back outside Movera.
gb = c['cardPayments']['cardRefundFailedAdmin']['givenBack']
for w in ('finance.edit', 'Idempotency-Key', 'refund.paid', 'sent', 'refund.given_back', 'card_refund_failure_settled', 'card_refund_failure_not_found', 'givenBackButton'):
    assert w in gb, w
g = api['paths']['/admin/refunds/card-failed/{failureId}/given-back']['post']
assert g['x-permission'] == 'finance.edit' and {'200', '202', '404', '409'} <= set(g['responses'])
assert S['GivenBackRequest']['required'] == ['note']
# Leading 05:33 (decision 122): the driver's booked ride shows pay in the car and the amount.
D = S['DriverReservation']
assert D['properties']['paymentMethod']['allOf'][0]['$ref'].endswith('/PaymentMethod')
assert D['properties']['payInCarAmount']['allOf'][0]['$ref'].endswith('/Money')
assert 'paymentMethod' not in D['required'] and 'payInCarAmount' not in D['required']
assert 'driverBookedRide' in c['cardPayments']['renewalRefused']
print('v0.18.254 given back, driver booked ride: ok')
# H's five changes (from L), leading Q40 and Q42 (2026-12-23 05:57/06:00).
assert 'release 1' in cp['releases'].lower() and 'release 2' in cp['releases'].lower() and "owner's own yes" in cp['releases']
assert 'never sent by themselves' in cp['waiting'] and 'by hand' in cp['waiting'] and 'after the switch' in cp['waiting']
assert 'unstamped' in cp['stamp'] and 'never guessed' in cp['stamp'] and 'company' in cp['stamp']
assert 'per driver' in cp['companyPayout'] and 'lowers the company' not in cp['companyPayout']
assert 'per company or per driver' not in cp['questions'] and 'per driver' in cp['questions']
assert 'one company payout per member' in cp['companyPayout'] and 'release 2' in cp['payee']
assert 'pause' in cp['sending'] and 'bank' in cp['sending'] and 'next payout' in cp['sending']
assert 'left' in cp['leftDriver'] and 'never sent to the driver' in cp['leftDriver']
gbw = c['cardPayments']['cardRefundFailedAdmin']['givenBackButton']
assert gbw == {'en': 'It is given back', 'sv': 'Den är återbetald', 'fr': 'Il est remboursé'}
assert 'draft' not in c['cardPayments']['cardRefundFailedAdmin']['givenBack'][-400:] and 'once' in c['cardPayments']['cardRefundFailedAdmin']['givenBack']
print('v0.18.254 H changes, button words: ok')
# Leading 06:27: the amount to take in the car = what the rider pays in the car (cashToCollect).
dbr = c['cardPayments']['renewalRefused']['driverBookedRide']
assert 'cashToCollect' in dbr and 'wallet' in dbr and 'discount' in dbr and '= the booked price' not in dbr
assert 'cashToCollect' in D['properties']['payInCarAmount']['description']
# Leading 06:34: no split call (0 old mixed payouts); H's ask: the weekly cut at a change of stay.
assert 'splitByHand' not in c['companyPay'] and '/admin/payouts/{payoutId}/split' not in api['paths'] and 'splittable' not in S['Payout']['properties']
assert 'change of stay' in cp['split'] and 'two weekly payouts' in cp['split'] and 'only for a payout made before' in cp['split']
print('v0.18.254 cash amount, weekly cut at a change of stay: ok')
# F's read (2026-12-23): given-back asks Stripe once more first; payInCarAmount = TripProjection.cashToCollect.
sa = c['cardPayments']['cardRefundFailedAdmin']['sentAfterAll']
assert sa.startswith(c['textsBefore0_18_254']['cardPayments.cardRefundFailedAdmin.sentAfterAll']) and 'given-back' in sa[-400:]
assert 'card_refund_sent' in c['cardPayments']['cardRefundFailedAdmin']['givenBack'] and 'payments_unavailable' in c['cardPayments']['cardRefundFailedAdmin']['givenBack']
assert 'TripProjection.cashToCollect (finish.cashToCollect once the ride has ended)' in dbr
assert '503' in api['paths']['/admin/refunds/card-failed/{failureId}/given-back']['post']['description'] or 'payments_unavailable' in api['paths']['/admin/refunds/card-failed/{failureId}/given-back']['post']['description']
print('v0.18.254 F read: ok')
# H's read (2026-12-23 07:34): only card-ride money is stamped to the company.
assert "the company when the driver is a member and not its owner at that moment, else the driver; only card-ride money is stamped to the company: a pay-in-car ride (the driver holds the cash) and a payment to Movera are always the driver's own (his debt, Q40)" in cp['stamp']
print('v0.18.254 H stamp: ok')
# Leading 07:21: the words of the member's line.
assert c['companyPay']['texts']['paidTo'] == {'en': 'Paid to {company}', 'sv': 'Utbetalt till {company}', 'fr': 'Versé à {company}'}
assert 'not named' not in cp['words'] and 'not named' not in cp['questions']
print('v0.18.254 paid to words: ok')
