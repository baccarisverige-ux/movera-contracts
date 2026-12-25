#!/usr/bin/env python3
"""v0.18.279 (owner's rule on money): cards, Apple Pay and Google Pay for rides booked for later are CLOSED BY DEFAULT; a
deploy opens nothing. Words only; the opening text of v0.18.278 stays readable before it. X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 279), c['version']
P = c['cardPayments']
L = P['laterRides']
assert L.index('v0.18.279') > L.index('v0.18.278') and 'CLOSED BY DEFAULT' in L and 'payment_method_not_available' in L[L.index('v0.18.279'):]
for t in (P['switchMethod'], c['bookLater']['card'], c['finish']['paymentMethods']['booking']):
    assert t.index('CLOSED UNTIL THE OWNER OPENS IT') > t.index('(cardPayments.laterRides: OPEN)'), t[-80:]
api = ' '.join(open('openapi.yaml', encoding='utf-8').read().split())
assert api.count('CLOSED UNTIL THE OWNER OPENS IT') >= 3
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.279 (CARDS FOR LATER RIDES CLOSED BY DEFAULT' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.279 cards for later rides closed by default: ok')
