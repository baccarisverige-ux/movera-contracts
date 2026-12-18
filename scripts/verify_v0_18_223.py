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
assert set(CP['errors']) >= {'card_payments_cash_only', 'payment_declined', 'payout_onboarding_unavailable'}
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
# Fable review (rebased on 0.18.222): 3DS, 402 reasons, status, saved cards, debts, refunds, payout.
assert c['version'] == '0.18.223' or tuple(map(int, c['version'].split('.'))) > (0, 18, 223)
assert 'payment_action_required' in CP['hold'] and 'paymentIntentId' in CP['hold'] and 'never the client secret' in CP['hold'] and '30 minutes' in CP['hold']
assert 'GET /rider/cards/intents/{paymentIntentId}' in CP['hold'] and 'setup_future_usage off_session' in CP['hold'] and 'capture_before (5 days' in CP['hold']
assert 'ONE new hold is placed about 1 day before pickup' in CP['hold'] and CP['statementDescriptor'] == 'MOVERA RIDE'
assert CP['consentText'] == 'By saving this card you allow Movera to charge it for the final price of your rides and for any amount you still owe after a ride, also when you are not in the app.'
assert 'consent: true' in CP['savedCards'] and 'card_in_use' in CP['savedCards'] and 'card_setup_rate_limited (5 per rider per hour, 20 per IP' in CP['savedCards'] and 'card_limit_reached' in CP['savedCards']
assert set(CP['errors']) >= {'card_in_use', 'card_setup_rate_limited', 'card_limit_reached'}
assert CP['disputes'].startswith('Disputes follow disputeHold') and 'Movera keeps only that amount' in CP['disputes'] and 'won dispute takes nothing' in CP['disputes'] and 'payment_failed' in CP['disputes']
assert 'claws the driver' not in CP['disputes']
assert '/webhooks/stripe-connect' in CP['connectWebhook'] and 'OWN secret' in CP['connectWebhook']
assert 'post' in P['/webhooks/stripe-connect'] and 'get' in P['/rider/cards/intents/{paymentIntentId}']
assert S['CardSetupIntent']['required'] == ['setupIntentId', 'clientSecret', 'customerId', 'customerSessionClientSecret', 'publishableKey', 'consentText']
assert S['SaveCardRequest']['required'] == ['paymentMethodId', 'consent']
assert 'same rider' in CP['hold'] and 'ride_fare' in CP['hold'] and 'covers the holdAmount' in CP['hold']
assert set(CP['errors']) >= {'payment_action_required', 'payment_declined', 'payment_method_required', 'card_not_found', 'paid_by_card_transfer'}
assert 'HTTP 402' in CP['errorsHttp'] and 'ErrorCode conflict' in CP['errorsHttp'] and 'reason only' in CP['errorsHttp']
assert 'authorized while the card is held' in CP['status'] and 'trips.card_state' in CP['status'] and 'server-only' in CP['status']
assert 'paymentStatus held' not in json.dumps(CP)
_DEBT223 = CP.get('debtBefore0228', CP['debt'])  # v0.18.228 (debtWallet) replaced cardPayments.debt; the v0.18.223 text is kept there (Rule 21)
assert '1 h, 24 h and 72 h' in _DEBT223 and 'next CARD ride' in _DEBT223 and 'LATER' in _DEBT223 and 'maxRiderDebt' in CP['debtNoBlock']
assert 'Take from driver' in CP['refunds'] and 'Never a Stripe transfer reversal' in CP['refunds'] and 'drivers.owes' in CP['refunds']
assert 'paid_by_card_transfer' in CP['payout'] and 'OLDER periods' in CP['payout']
assert 'REPLACED by v0.18.223, see cardPayments.replaces' in c['bookLater']['card']
for path, m in [('/rider/cards/setup-intent', 'post'), ('/rider/cards', 'post'), ('/rider/cards', 'get'), ('/rider/cards/{paymentMethodId}', 'delete'), ('/rider/card-debts', 'get')]:
    assert m in P[path], (path, m)
    assert P[path][m]['x-actor'] == ['rider'], path
assert '402' in P['/trips']['post']['responses']
assert S['CardDebt']['properties']['status']['enum'][:2] == ['open', 'next_payment']  # v0.18.228 (debtWallet) adds disputed, paid, waived
for n in ('SavedCard', 'SavedCardList', 'CardSetupIntent', 'SaveCardRequest', 'CardDebtList'):
    assert n in S, n
def adopt(x):
    ok = x['riderMatches'] and x['purpose'] == 'ride_fare' and x['state'] == 'requires_capture' and x['amount'] >= x['holdAmount']
    return 'adopted' if ok else 'payment_declined'
for x in fx['adoptHold']: assert adopt(x) == x['result'], x
assert fx['debtRetryHours'] == [1, 24, 72]
for card in fx['savedCards']['list']['cards']: assert set(card) == set(S['SavedCard']['required'])
for d in fx['cardDebts']['debts']: assert set(d) == set(S['CardDebt']['required']) and d['status'] in ('open', 'next_payment')
assert {r['reason'] for r in fx['savedCards']['bookingRefusals']} == {'payment_method_required', 'card_not_found'}
assert set(fx['savedCards']['setupIntent']) == set(S['CardSetupIntent']['required']) and fx['savedCards']['saveRequest']['consent'] is True
assert fx['savedCards']['limits'] == {'setupPerRiderPerHour': 5, 'setupPerIpPerHour': 20, 'maxCards': 10}
assert CP['settledFunds'].startswith('Drivers are paid only from settled funds.') and 'hold_reason unsettled' in CP['settledFunds'] and '7 days assumed' in CP['settledFunds']
assert CP['disputeHold'].startswith('While a card ride has an open dispute') and 'never taken twice' in CP['disputeHold']
assert 'settled funds' in S['DriverPayoutAccount']['description'] and 'hold_reason dispute' in S['DriverPayoutAccount']['description']
assert CP['routeChangeHold'].startswith('Route change on a card ride (owner 2026-12-14)') and 'trip_card_holds' in CP['routeChangeHold'] and 'oldest first' in CP['routeChangeHold']
assert 'payExtraInCar' not in CP and 'paying that part in the car' not in CP['routeChangeHold']
assert 'If refused, the rider must use another card, Apple Pay or Google Pay; otherwise the change is not made.' in CP['routeChangeHold']
assert 'after booking, a ride can NEVER switch to pay in car (cash) from card/Apple Pay/Google Pay. A pay-in-car ride CAN switch to card/Apple Pay/Google Pay, and non-cash methods can switch between each other; the new method gets its hold first, and if it is refused the ride keeps its old method.' in CP['methodLocked']
assert 'google_pay' in c['paymentMethods'] and 'google_pay' in c['zonePaymentMethods']['values'] and 'Android only' in CP['googlePay']
for _n in ('PaymentMethod', 'ZonePaymentMethod', 'TipMethod'):
    _e = S[_n]['enum']; assert _e.index('google_pay') == _e.index('apple_pay') + 1, _n
_pt = P['/trips/{tripId}']['patch']
assert '402' in _pt['responses'] and 'EXTRA hold' in _pt['description']
assert 'payExtraInCar' not in S['UpdateTripRequest']['properties'] and 'can NEVER switch to pay in car' in _pt['description']
def extra_hold(new_price, pct, held): return max(0, -(-new_price * (100 + pct) // 100) - held)
assert extra_hold(15000, 20, 12000) == 6000 and extra_hold(9000, 20, 12000) == 0
def capture_across(holds, final):
    out = []
    for h in holds:
        take = min(h, final); out.append(take); final -= take
    return out, final
assert capture_across([12000, 6000], 15000) == ([12000, 3000], 0) and capture_across([12000], 13000) == ([12000], 1000)
assert 'reason payment_method_locked' in CP['methodLocked']
_bk = c['finish']['paymentMethods']['booking']
assert 'stays unavailable' not in _bk and 'payment_method_locked' in _bk and 'google_pay in a zone where the admin turned it off → 400 invalid_request, reason payment_method_off' in _bk
assert c['finish']['paymentMethods']['bookingBefore223'].startswith('Replaced in v0.18.223 (kept, Rule 21): ')
assert 'wallet balance IS allowed to switch to pay in car' in CP['methodLocked'] and 'wallet balance IS allowed to switch to pay in car' in c['finish']['paymentMethods']['booking']
assert CP['switchMethod'].startswith('After booking and during the ride the rider may change how the ride is paid') and 'trip_ended' in CP['switchMethod'] and 'payment_method_locked' in CP['switchMethod']
assert 'driver loses ONLY his share of that amount' in CP['disputes'] and 'card_dispute_lost' in CP['disputes'] and 'claws back only the part above it' not in CP['disputes']
assert CP['disputesBeforeLostRule'].startswith('Replaced in v0.18.223 (kept, Rule 21): ')
assert 'cardPayments.switchMethod' in S['UpdateTripRequest']['properties']['paymentMethod']['description'] and 'trip_ended' in _pt['responses']['409']['description'] and 'switch' in _pt['responses']['402']['description']
assert 30 * 80 // 100 == 24  # lost dispute: disputed x earnings / fare
# Fable 2 payment review (2026-12-14, same version): business profile, en/sv/fr texts, dispute hold (old text kept), M5 shapes.
_bp = CP.get('businessProfileBefore', CP['businessProfile'])  # v0.18.227: the card-only rule is kept as businessProfileBefore (Rule 21)
assert 'card, Apple Pay or Google Pay ONLY' in _bp and 'never pay in car' in _bp and 'never the wallet' in _bp and 'business_profile_card_only' in _bp
assert 'business_profile_card_only' in CP['errors'] and CP['errors']['business_profile_card_only'].startswith('400 invalid_request')
_rp = S['CreateTripRequest']['properties']['rideProfile']
assert _rp['enum'] == ['personal', 'business'] and _rp['default'] == 'personal' and 'rideProfile' not in S['CreateTripRequest'].get('required', [])
assert 'business_profile_card_only' in P['/trips']['post']['responses']['400']['description']
_L = {'en', 'sv', 'fr'}
assert set(CP['consentTexts']) == _L and all(CP['consentTexts'][k].strip() for k in _L)
assert CP['consentTexts']['en'] == CP['consentText'], 'consentTexts.en = consentText'
assert 'consentTexts' in CP['consentTextLanguage'] and 'consentTexts' in S['CardSetupIntent']['properties']['consentText']['description']
for _r in ('payment_declined', 'payment_action_required', 'payment_method_locked', 'card_in_use', 'business_profile_card_only', 'payment_switch_limit'):
    assert _r in CP['errorTexts'], _r
for _r, _t in CP['errorTexts'].items():
    assert set(_t) == _L and all(_t[k].strip() for k in _L), _r
    assert 'car' not in _t['en'].lower().replace('card', ''), ('no pay-in-car offer', _r)
assert 'never the server' in CP['errorTextsRule'] and 'errorTexts' in S['Error']['description']
assert 'driver loses ONLY his share' in CP['disputeHold'] and '24 kr' in CP['disputeHold']
assert CP['disputeHoldBefore'].startswith('Replaced in v0.18.223 (Fable 2 B2; kept, Rule 21): While a card ride has an open dispute')
assert CP['disputeHoldBefore'] != CP['disputeHold']
assert CP['refundsBefore'].startswith('Replaced in v0.18.223 (Fable 2 M1; kept, Rule 21): ')
# M5: the server answers must equal these shapes (contract side fixed here).
def _shape(n, req):
    assert S[n]['required'] == req and list(S[n]['properties']) == req and S[n].get('additionalProperties') is False, n
_shape('SavedCard', ['paymentMethodId', 'brand', 'last4', 'expMonth', 'expYear', 'createdAt'])
# v0.18.228 (Fable step-8 G1) adds an OPTIONAL publishableKey after these three (additive): required unchanged.
_CPI = ['paymentIntentId', 'clientSecret', 'status']
assert S['CardPaymentIntentSecret']['required'] == _CPI and list(S['CardPaymentIntentSecret']['properties'])[:3] == _CPI and S['CardPaymentIntentSecret'].get('additionalProperties') is False, 'CardPaymentIntentSecret'
_CDREQ = ['amount', 'tripId', 'status', 'createdAt', 'nextRetryAt']  # v0.18.228 (debtWallet) adds optional fields after these (additive)
assert S['CardDebt']['required'] == _CDREQ and list(S['CardDebt']['properties'])[:5] == _CDREQ and S['CardDebt'].get('additionalProperties') is False, 'CardDebt'
assert '201' in P['/rider/cards']['post']['responses'] and '200' not in P['/rider/cards']['post']['responses']
assert '204' in P['/rider/cards/{paymentMethodId}']['delete']['responses'] and '200' not in P['/rider/cards/{paymentMethodId}']['delete']['responses']
assert 'get' in P['/admin/payments/card'] and 'post' in P['/admin/payments/card-alerts/{alertKey}/close']
assert S['CardMoneyOverview']['required'] == ['debts', 'disputes', 'heldShares', 'transfers', 'accounts', 'alerts']
assert S['TripProjection']['properties']['cardPayment']['allOf'][0]['$ref'].endswith('/CardPaymentState')
assert 'payment_switch_limit' in CP['errors'] and '3 times' in CP['switchLimit'] and 'payout_country_not_supported' in CP['errors']
print('v0.18.223 card payments: OK')

# 0.18.225 merge check (Fable, 2026-12-15): the card stack released above tag v0.18.224 holds BOTH contracts main's
# airport pickup (airportPickup, v0.18.224) and the card payments (cardPayments), with their openapi parts and paths.
def _merge_check():
    import json, os
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    c = json.load(open(os.path.join(root, "contract.json"), encoding="utf-8"))
    problems = []
    for key in ("airportPickup", "cardPayments"):
        if not isinstance(c.get(key), dict):
            problems.append(f"contract.json#{key} is missing")
    parts = os.listdir(os.path.join(root, "tools", "openapi_parts"))
    for part in ("2310_card_payments_v0_18_223.py", "2320_airport_pickup_v0_18_224.py"):
        if part not in parts:
            problems.append(f"tools/openapi_parts/{part} is missing")
    api = open(os.path.join(root, "openapi.yaml"), encoding="utf-8").read()
    for path in ("/rider/airports:", "/rider/cards:"):
        if path not in api:
            problems.append(f"openapi.yaml has no path {path[:-1]}")
    if tuple(int(x) for x in c["version"].split(".")) <= (0, 18, 224):
        problems.append(f"version {c['version']} is not above 0.18.224")
    if problems:
        print("v0.18.225 merge: " + "; ".join(problems))
        sys.exit(1)
    print("v0.18.225 merge: airportPickup and cardPayments both present: ok")


_merge_check()
