#!/usr/bin/env python3
# v0.18.230 B4 (owner 2026-12-19 "build all", Fable GO): Receipt.payment { brand, last4 } is also sent for
# apple_pay / google_pay when the card was stored at hold time. Additive, no new field. Fails before v0.18.230.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 230), 'version 0.18.230 or later'
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version'])
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
R = c['finish']['receipt']
# fields226 stays word for word (as released in v0.18.226).
assert R['fields226'].startswith('v0.18.226 P1b (owner 2026-12-16, the simple receipt like Uber')
assert 'Receipt.payment { brand, last4 } for a card ride with a saved card (Apple Pay / Google Pay: absent, nothing is stored).' in R['fields226']
F = R['fields230']
assert list(R).index('fields230') == list(R).index('fields226') + 1
for w in ('ALSO sent for an apple_pay or google_pay ride', 'stored at hold time', 'stays absent', 'Receipt.paymentMethod', 'no new field', '"Apple Pay · Visa •••• 4242"'):
    assert w in F, w
# openapi: no new Receipt field; descriptions carry fields230.
S = yaml.safe_load(open('openapi.yaml'))['components']['schemas']
RP = S['Receipt']['properties']
assert set(RP['payment']['properties']) == {'brand', 'last4'} and RP['payment']['required'] == ['brand', 'last4']
assert 'paymentMethod' in RP and 'fields230' in RP['payment']['description']
assert F in S['Receipt']['description'] and R['fields226'] in S['Receipt']['description']
# Fixture: the line the app builds.
NAME = {'apple_pay': 'Apple Pay', 'google_pay': 'Google Pay'}
BRAND = {'visa': 'Visa', 'mastercard': 'Mastercard'}
fx = json.load(open('fixtures/card_payments.json'))['receiptPayment230']['cases']
assert {x['paymentMethod'] for x in fx} == {'card', 'apple_pay', 'google_pay'}
for x in fx:
    assert x['payment'] == x['storedCard'], 'payment sent exactly when the card was stored'
    card = BRAND[x['payment']['brand']] + ' •••• ' + x['payment']['last4'] if x['payment'] else None
    want = card if x['paymentMethod'] == 'card' else (NAME[x['paymentMethod']] + (' · ' + card if card else ''))
    assert x['line'] == want, x
# Rule 25: the v0.18.225 note moved to CHANGELOG.md word for word.
_k = '\nv0.18.225 (DRIVER-WALLET-PAYOUT-DETAILS'
assert _k in ch and _k not in md and 'the v0.18.225 note moved in v0.18.230' in md
assert '\nv0.18.230 (B4 WALLET RECEIPT CARD' in md
print('v0.18.230 B4 wallet receipt card ok')
