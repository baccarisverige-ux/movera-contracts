#!/usr/bin/env python3
# v0.18.244 (text only, Fable 1): the last texts before the trains copy the contract; every old text kept (textsBefore0_18_244).
import json
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 244), 'version 0.18.244 or later'
B = c['textsBefore0_18_244']
assert len(B) == 11, 'note and 10 places'
for p, old in B.items():
    if p == 'note':
        continue
    o = c
    for k in p.split('.'):
        o = o[k]
    assert type(o) is type(old) and o != old, p
R = 'A refund or a lost dispute never reverses the credit; what the driver carries is one adjustment.'
assert R in c['moveraCredit']['reversal'] and R in c['finish']['refund']['driverShare']
D, L, P = c['dispatchReoffer'], c['longRide'], c['cardPayments']
assert 'the number needed falls one by one until somebody can be asked' in D['rule'] and 'counts as met' not in D['rule']
assert 'always for drivers who were asked but did not say no (their offer was taken back)' in D['legacy']
assert '403 forbidden, reason super_admin_only; unchanged values pass' in L['settings']['save'] and 'Standard is never On (400 invalid_document)' in L['settings']['save']
assert 'driverAccepted: decided' in L['textsStatus'] and '8 seconds, once per askId, with no push' in L['textsStatus']
for lang, w in (('en', 'The final price shows at the end.'), ('sv', 'Slutpriset visas i slutet.'), ('fr', "Le prix final s'affiche à la fin.")):
    assert L['texts']['driverAccepted'][lang].endswith(w) and '{max}' in L['texts']['driverAccepted'][lang], lang
assert 'only pay in the car until the hold repairs are live' in P['laterRides'] and '400 invalid_request, reason payment_method_not_available' in P['laterRides']
for t in (c['bookLater']['card'], c['finish']['paymentMethods']['booking'], P['switchMethod']):
    assert 'cardPayments.laterRides' in t
assert 'held, not charged, at booking' in c['bookLater']['card']
md, ch = open('CONTRACT.md', encoding='utf-8').read(), open('CHANGELOG.md', encoding='utf-8').read()
assert '- **Card** (Q4): held, not charged, at booking' in md and '- **Card** (Q4): charged in full at booking' not in md and '- **Card** (Q4): charged in full at booking' in ch
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.244 (LAST TEXTS' in md + ch
_k = '\nv0.18.237 (IDENTITY CHECK'
assert _k in ch and _k not in md and 'note moved in v0.18.244' in md
print('v0.18.244 last texts: ok')
