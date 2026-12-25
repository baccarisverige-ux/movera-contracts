#!/usr/bin/env python3
"""v0.18.311: the rider approves her own dearer change on an Apple Pay or Google Pay ride in the wallet's sheet
(cardPayments.walletRiderApproval): optional walletPaymentMethodId on three requests, 402 wallet_no_higher_price without
it, only the missing part held on the new method. Off stays off. X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 311), c['version']
P = c['cardPayments']
W = P['walletRiderApproval']
assert set(W) == {'since', 'note', 'rule', 'field', 'hold', 'check', 'limits', 'inside', 'app', 'others'}
for k, words in {'rule': ('PATCH /trips/{tripId} with routeQuoteId', 'raise-price', 'reschedule', 'wallet_no_higher_price', 'nothing is asked at Stripe', 'never used'),
                 'hold': ('Only the missing part', 'on the NEW method', 'keeps its first hold'), 'check': ('payment_method_not_available', 'waiting hold is cancelled'),
                 'limits': ('a refusal counts', '429 card_attempts_blocked'), 'inside': ('no approval',), 'app': ('NEW total', 'new Idempotency-Key', 'stays as it was')}.items():
    for t in words:
        assert t in W[k], (k, t)
V = 'v0.18.311 (cardPayments.walletRiderApproval): '
for t in (P['routeChangeHold'], P['errors']['wallet_no_higher_price'], P['walletBinding']['rule'], P['cardTestingLimits']['notCounted'],
          P['cardTestingLimits']['blocked'], c['bookLater']['rider']['changeCardHold']):
    assert V in t, t[-120:]
assert P['walletAgreement'].get('required') is False, 'the wallet agreement stays off'
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = o['components']['schemas']
for n in ('UpdateTripRequest', 'RaisePriceCommand', 'RescheduleCommand'):
    p = S[n]['properties']['walletPaymentMethodId']
    assert p['type'] == 'string' and p['pattern'] == '^pm_[A-Za-z0-9_]{1,250}$', n
    assert 'walletPaymentMethodId' not in S[n].get('required', []), n
for u, m in (('/trips/{tripId}', 'patch'), ('/trips/{tripId}/raise-price', 'post'), ('/trips/{tripId}/reschedule', 'post')):
    assert W['rule'] in o['paths'][u][m]['description'], u
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.311 (WALLET RIDE GETS DEARER' in md + open('CHANGELOG.md', encoding='utf-8').read()
print("v0.18.311 the rider approves her own dearer wallet change: ok")
