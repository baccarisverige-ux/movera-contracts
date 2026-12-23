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
assert "Paid to {company}" in cp['words'] and 'question' in cp['words']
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
for w in ('finance.edit', 'Idempotency-Key', 'refund.paid', 'sent', 'refund.given_back', 'card_refund_failure_settled', 'card_refund_failure_not_found', 'draft'):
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
