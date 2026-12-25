#!/usr/bin/env python3
"""v0.18.302 (R15): a raise on a card, Apple Pay or Google Pay ride from an app before 0.18.245 is saved only while what
the ride holds covers the new price; else 400 raise_too_high. Words only; additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 302), c['version']
B = c['textsBefore0_18_302']
notes = {
    'dispatch.raisePrice.note': c['dispatch']['raisePrice']['note'],
    'cardPayments.routeChangeHold': c['cardPayments']['routeChangeHold'],
    'cardPayments.errors.wallet_no_higher_price': c['cardPayments']['errors']['wallet_no_higher_price'],
}
for k, now in notes.items():
    assert now.startswith(B[k]) and ' v0.18.302: ' in now[len(B[k]):], k
    for t in ('before 0.18.245', 'no version', 'raise_too_high'):
        assert t in now[len(B[k]):], (k, t)
n = notes['dispatch.raisePrice.note'][len(B['dispatch.raisePrice.note']):]
for t in ('only while what the ride holds covers the new price', '400 invalid_request', 'nothing is held or charged', 'pay-in-car ride is raised as before',
          'that is not the true reason'):
    assert t in n, t
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert n.strip() in o['paths']['/trips/{tripId}/raise-price']['post']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.302 (RAISE FROM AN OLDER APP ON A CARD RIDE' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.302 a raise from an older app on a card ride: ok')
