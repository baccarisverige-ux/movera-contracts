#!/usr/bin/env python3
# v0.18.223 (CARD-APPLEPAY, owner 2026-12-14): card + Apple Pay per zone (default OFF, hold extra % default 20),
# hold at booking, capture at finish, debt without block, driver payout account (Stripe Connect Express)
# (contract.json#cardPayments, fixtures/card_payments.json, openapi part 2310). Fails on main, passes here.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 223), 'version 0.18.223 or later'
CP = c['cardPayments']
assert CP['since'] == '0.18.223'
assert CP['defaults'] == {'on': False, 'holdPercent': 20, 'holdPercentMin': 0, 'holdPercentMax': 100}
assert c['configDefaults']['cardPayments'] == {'on': False, 'holdPercent': 20}
assert CP['cashOnlyCountries'] == ['TN']
for k in ('replaces', 'debtNoBlock', 'note', 'zoneSwitch', 'served', 'hold', 'capture', 'debt', 'riderApp', 'driverApp', 'payout', 'refunds', 'testMode'):
    assert isinstance(CP[k], str) and CP[k], k
assert 'HELD at booking' in CP['replaces'] and 'NOT captured' in CP['replaces'] and 'Q4' in CP['replaces']
assert 'rider_debt_above_max' in CP['debtNoBlock'] and 'never blocks booking' in CP['debtNoBlock']
assert 'Dispatch \u203a Rides & stops' in CP['zoneSwitch'] and 'country standard' not in CP['zoneSwitch'] and 'confirm' in CP['zoneSwitch']
assert 'NOT blocked' in CP['debt'] and 'Link kept ON' in CP['riderApp'] and 'DEFAULT' in CP['riderApp']
assert 'pay in car is the default until a card is added' in CP['riderApp']
assert 'Movera pays the Stripe fee' in CP['payout'] and 'heldBalance' in CP['payout']
assert 'TEST' in CP['note'] and 'test keys only' in CP['testMode']
assert set(CP['errors']) == {'card_payments_cash_only', 'payment_declined', 'payout_onboarding_unavailable'}
d = yaml.safe_load(open('openapi.yaml'))
S, P = d['components']['schemas'], d['paths']
cs = S['CardPaymentsSettings']['properties']
assert cs['on']['default'] is False and cs['holdPercent']['default'] == 20 and (cs['holdPercent']['minimum'], cs['holdPercent']['maximum']) == (0, 100)
for n in ('RiderAppConfig', 'DriverAppConfig'):
    assert S[n]['properties']['cardPayments']['allOf'][0]['$ref'].endswith('/CardPaymentsSettings'), n
assert S['DriverPayoutAccount']['properties']['status']['enum'] == ['none', 'pending', 'active']
assert 'REPLACED by v0.18.223, see cardPayments.replaces' in c['bookLater']['card']
assert 'HELD at booking' in P['/trips']['post']['description'] and 'rider_debt_above_max' in P['/trips']['post']['description']
assert 'get' in P['/driver/payout-account'] and 'post' in P['/driver/payout-account/onboarding-link']

# Reference rules (what the server and apps must do).
def hold(price, pct): return -(-price * (100 + pct) // 100)
def capture(h, final): return (min(h, final), max(0, final - h), max(0, h - final))
def served(country, on, admin, takes):
    card_ok = on and country not in CP['cashOnlyCountries']
    return [m for m in admin if m == 'cash' or (card_ok and m in takes)]
def rider_default(apple, cards): return 'apple_pay' if apple else ('card' if cards else 'cash')
fx = json.load(open('fixtures/card_payments.json'))
for h in fx['holds']: assert hold(h['price'], h['holdPercent']) == h['hold'], h
for x in fx['captures']: assert capture(x['hold'], x['final']) == (x['capture'], x['extraCharge'], x['released']), x
for x in fx['served']: assert served(x['country'], x['on'], x['adminMethods'], x['serverTakes']) == x['available'], x
for x in fx['riderDefault']: assert rider_default(x['applePayOnPhone'], x['savedCards']) == x['default'], x
print('v0.18.223 card payments: OK')
