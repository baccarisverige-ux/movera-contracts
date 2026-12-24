#!/usr/bin/env python3
"""v0.18.278 (owner 2026-12-24 22:50 UTC): cards, Apple Pay and Google Pay are open for rides booked for later. Words only;
the closed rule of v0.18.244 stays readable before it. X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 278), c['version']
P = c['cardPayments']
L = P['laterRides']
assert L.startswith('v0.18.244 (Fable 1, 2026-12-22)') and L.index('v0.18.278') > L.index('repairs are live')
assert 'OPEN' in L and 'Klarna, Revolut Pay and Link stay closed for later rides' in L
for t in (P['switchMethod'], c['bookLater']['card'], c['finish']['paymentMethods']['booking']):
    assert 'v0.18.278' in t and '(cardPayments.laterRides: OPEN)' in t, t[-80:]
api = open('openapi.yaml', encoding='utf-8').read()
assert ' '.join(api.split()).count('(cardPayments.laterRides: OPEN)') >= 3
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.278 (CARDS FOR LATER RIDES OPEN' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.278 cards for later rides open: ok')
