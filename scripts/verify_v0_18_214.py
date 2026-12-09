#!/usr/bin/env python3
# v0.18.214 (rider wallet for pay-in-car): CountryRules.wallet.useOnPayInCar (default off), CreateTripRequest.useWalletBalance
# per ride (forced on while the balance is negative), cashDue = fare - discount - wallet + debt, Quote.walletPart / payInCar,
# POST /rider/vouchers/redeem (shape of movera-server draft PR #379) (contract.json#walletPayInCar, openapi part 2280).
# Fails on main, passes here.
import json, re, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 214), 'version 0.18.214 or later'
W = c['walletPayInCar']
assert W['since'] == '0.18.214'
st = W['setting']
assert (st['name'], st['field'], st['default'], st['scope']) == ('wallet.useOnPayInCar', 'CountryRules.wallet.useOnPayInCar', False, 'country'), 'setting default off per country'
assert c['configDefaults']['walletPayInCar'] == {'useOnPayInCar': False}
assert 'NOT a payment method' in W['note'] and 'never a discount' in W['note'], 'wallet_not_a_payment_method'
pr = W['perRide']
assert pr['field'] == 'CreateTripRequest.useWalletBalance' and pr['default'] is True
assert 'read as true' in pr['forcedWhenNegative'] and 'disabled' in pr['forcedWhenNegative'] and 'useWalletBalance wins' in pr['rule']
F = W['formula']
assert F['order'] == ['fare', 'discount', 'wallet', 'debt'], 'cash_due_order_discount_then_wallet'
assert 'full price' in F['rule'] and 'never below 0' in F['rule']
for k, t in W['texts'].items():
    assert set(t) == {'sv', 'en', 'fr'} and all(t.values()), 'texts_sv_en_fr ' + k
assert W['texts']['receiptLine'] == {'sv': 'Betalt från ditt Movera-saldo', 'en': 'Paid from your Movera balance', 'fr': 'Payé avec votre solde Movera'}
V = W['vouchers']
assert V['route'] == 'POST /rider/vouchers/redeem' and 'CREDITED to the wallet' in V['rule'] and 'never a ride discount' in V['rule']
assert V['errors']['voucher_invalid']['status'] == 400 and V['errors']['voucher_invalid']['code'] == 'invalid_request'
assert all(V['errors'][k]['status'] == 409 and V['errors'][k]['code'] == 'conflict' for k in ('voucher_expired', 'voucher_used'))
for r in ('voucher_invalid', 'voucher_expired', 'voucher_used', 'wallet_setting_country_only'):
    assert r in c['errors']['reason'], r
assert 'no top-up, card or Swish' in W['ruleD']

# Reference: the cash the driver collects (minor units), discount first, wallet after, negative balance pays nothing.
def cash_due(fare, discount, balance, use, setting_on):
    after = max(0, fare - discount)
    if balance < 0: use = True  # forced on
    wallet = max(0, min(balance, after)) if (setting_on and use) else 0
    debt = -balance if balance < 0 else 0
    return after - wallet + debt, wallet
assert cash_due(15000, 0, 1500, True, True) == (13500, 1500)
assert cash_due(15000, 2000, 20000, True, True) == (0, 13000), 'wallet after the discount, never below 0'
assert cash_due(15000, 2000, 1500, False, True) == (13000, 0), 'switch off'
assert cash_due(15000, 0, 1500, True, False) == (15000, 0), 'setting off = today'
assert cash_due(15000, 0, -3000, False, True) == (18000, 0), 'negative: forced on, pays nothing, debt added'
assert cash_due(15000, 0, -3000, False, False) == (18000, 0), 'debt rule unchanged with the setting off'
code = re.compile(V['codePattern'])
assert code.fullmatch(' summer-25 '.strip().upper()) and not code.fullmatch('ab') and not code.fullmatch('A B C D')

spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']
P = spec['paths']
u = S['CreateTripRequest']['properties']['useWalletBalance']
assert u['type'] == 'boolean' and u['default'] is True and 'useWalletBalance' not in S['CreateTripRequest'].get('required', [])
assert 'walletFirst' in S['CreateTripRequest']['properties'], 'walletFirst kept (Rule 21)'
assert S['TripProjection']['properties']['useWalletBalance']['type'] == 'boolean' and S['TripProjection']['properties']['useWalletBalanceLocked']['type'] == 'boolean'
for k in ('walletPart', 'payInCar'):
    assert S['Quote']['properties'][k]['allOf'][0]['$ref'].endswith('/Money') and k not in S['Quote'].get('required', [])
w = S['CountryRules']['properties']['wallet']
assert w['properties']['useOnPayInCar']['default'] is False and 'wallet' not in S['CountryRules'].get('required', [])
assert S['RiderAppConfig']['properties']['wallet']['properties']['useOnPayInCar']['default'] is False
op = P['/rider/vouchers/redeem']['post']
assert op['x-actor'] == ['rider'] and op['requestBody']['content']['application/json']['schema']['$ref'].endswith('/VoucherRedeemCommand')
assert op['responses']['200']['content']['application/json']['schema']['$ref'].endswith('/VoucherRedeemed')
assert any(p.get('$ref', '').endswith('/IdempotencyKey') for p in op['parameters'])
vr = S['VoucherRedeemed']
assert vr['required'] == ['voucherId', 'code', 'credited', 'balance', 'redeemedAt', 'alreadyRedeemed']
assert S['VoucherRedeemCommand']['required'] == ['code']
assert '/wallet/topup' in P, 'top-up route kept, unused (Rule 21)'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and 'v0.18.214 (rider wallet for pay-in-car' in md
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.214 (rider wallet for pay-in-car; Rule 21 / Rule 25: moved from CONTRACT.md' in ch and 'v0.18.204 (live pickup ETA on Choose your ride' in ch
print('verify_v0_18_214: wallet pay-in-car + voucher redeem ok')
