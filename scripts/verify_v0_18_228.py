#!/usr/bin/env python3
# v0.18.228 (DEBT-NEGATIVE-WALLET + DEBT-RETRY-DAILY, owner 2026-12-15 / 2026-12-16 Q14, Q15, W1-W3): a card debt is
# shown as a negative Movera wallet balance with its ride, paid down by Movera credit, retried once a day (max 8 tries,
# hard stop on do-not-retry declines), taken by the next ride paid in the app, never blocking and never on a pay-in-car
# trip (contract.json#debtWallet, cardPayments.capture / debt / debtNoBlock / cardDebts / adminViews,
# fixtures/card_debt_wallet.json, openapi part 2360). Fails before v0.18.228, passes here.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 228), 'version 0.18.228 or later'
D, CP = c['debtWallet'], c['cardPayments']
assert D['since'] == '0.18.228'
KEYS = ('note', 'ledger', 'endOfRide', 'shownBalance', 'olderApps', 'creditPaysDebt', 'noBlock', 'noCash', 'nextRide',
        'dailyRetry', 'tries', 'hardStop', 'networkGuard', 'payNow', 'notices', 'disputed', 'refund', 'noInterest', 'admin', 'settings', 'erasure')
for k in KEYS:
    assert isinstance(D[k], str) and D[k].strip(), k
assert set(D['apps']) == {'server', 'admin', 'rider'} and 'driver' not in D['apps']

# cardPayments: only these keys change; each old text kept (Rule 21).
for k in ('capture', 'debt', 'debtNoBlock', 'cardDebts', 'adminViews'):
    old = CP[k + 'Before0228']
    assert old.startswith('Replaced in v0.18.228 (debtWallet; kept, Rule 21): '), k
    assert CP[k] != old[len('Replaced in v0.18.228 (debtWallet; kept, Rule 21): '):], k + ' changed'
    assert 'debtWallet' in CP[k], k + ' points to debtWallet'
assert '1 h, 24 h and 72 h' in CP['debtBefore0228'] and '1 h, 24 h and 72 h' not in CP['debt']
assert 'NOT blocked' in CP['debt'] and 'rider_debt_above_max' in CP['debtNoBlock'] and 'never blocks booking' in CP['debtNoBlock'] and 'maxRiderDebt' in CP['debtNoBlock']

# Owner texts that must be in the rules.
assert 'the whole due is that ONE off-session charge' in D['endOfRide']
assert 'never a smaller' in D['endOfRide'] and 'NOT counted' in D['endOfRide'] and 'ride_extra:' in D['endOfRide']
assert 'rider_card_debts' in D['ledger'] and 'never written into rider_wallets.balance_minor' in D['ledger']
assert 'riderDebt' in D['noBlock'] and 'rider_debt_above_max' in D['noBlock'] and 'maxRiderDebt' in D['noBlock']
for w in ('outstanding_fee', 'cashToCollect', 'cashDue', 'Rider.outstanding', 'driver app'):
    assert w in D['noCash'], w
assert 'card_debt_paid' in D['creditPaysDebt'] and 'oldest debt first' in D['creditPaysDebt'] and 'not a card try' in D['creditPaysDebt']
assert 'GET /wallet/entries' in D['olderApps'] and 'kind charge for a card_debt_paid entry' in D['olderApps']
assert 'X-Contract-Version' in D['olderApps'] and '0.18.228' in D['olderApps'] and 'X-App-Version' not in json.dumps(D)
assert 'card_debt:<debtId>:<k>, k = the number of tries made before it (0 for the first)' in D['dailyRetry'] and 'same keys as the retries since v0.18.223' in D['dailyRetry']
assert 'its OWN charge' in D['nextRide'] and 'never inside' in D['nextRide']
assert 'NEVER tried again' in D['hardStop'] and 'authentication_required' in D['hardStop'] and 'docs.stripe.com/declines/codes' in D['hardStop']
assert 'checked against the live pages docs.stripe.com/declines/codes and docs.stripe.com/declines/card on 2026-12-16 (Fable); check again when card is switched ON' in D['hardStop']
assert 'Pay now with the SAME card' in D['hardStop'] and 'tryNeedsYou' in D['hardStop']
assert '14' in D['networkGuard'] and '30 days' in D['networkGuard'] and '9' in D['networkGuard'] and '24 hours' in D['networkGuard'] and 'not a try' in D['networkGuard']
assert 'ALL recorded tries' in D['tries'] and 'only while tries < maxTries' in D['tries']
assert 'not counted' in D['shownBalance'] and 'still listed' in D['shownBalance']
assert 'Idempotency-Key' in D['payNow'] and 'full amount only' in D['payNow'] and 'payment_action_required' in D['payNow']
assert 'no interest' in D['noInterest'].lower() and 'no fee' in D['noInterest'].lower()
assert 'no try of any kind' in D['disputed'] and 'finance.edit' in D['disputed']
assert 'lowers the debt first' in D['refund'] and 'disputed' in D['refund']
ST = D['statuses']
assert ST[:5] == ['open', 'next_payment', 'disputed', 'paid', 'waived']  # v0.18.230 adds written_off (additive)
HARD = set(D['hardStopDeclineCodes']); ADV = set(D['hardStopAdviceCodes'])
OFF = set(D['offSessionStopDeclineCodes'])
assert {'lost_card', 'stolen_card', 'fraudulent', 'pickup_card', 'restricted_card', 'invalid_account', 'invalid_expiry_month', 'invalid_expiry_year', 'pin_try_exceeded'} <= HARD
assert 'do_not_try_again' in HARD and 'do_not_try_again' in ADV, 'do_not_try_again: a (deprecated) decline code AND an advice code on the live page (2026-12-16)'
assert OFF == {'authentication_required', 'authentication_not_handled'} and not HARD & OFF, 'authentication stops off-session tries only'
assert ADV == {'do_not_try_again', 'confirm_card_data'}
assert not HARD & {'insufficient_funds', 'generic_decline', 'try_again_later', 'processing_error'}, 'soft declines are retried'
for k, t in D['texts'].items():
    assert set(t) == {'sv', 'fr', 'en'} and all(t[l].strip() for l in t), k
assert 'tomorrow' not in json.dumps(D['texts']['tryFailed']) and 'Pay now' in D['texts']['tryNeedsYou']['en']
assert {'tryFailed', 'tryStopped', 'tryNeedsYou', 'paid', 'paidByCredit', 'quoteLine', 'walletRow', 'payNow'} <= set(D['texts'])
# Fable step-8 Q3: the rider's wallet history label of a card_debt_paid entry (Movera credit paid a card debt, W3).
assert {'entryCardDebtPaid'} <= set(D['texts']), 'debtWallet.texts.entryCardDebtPaid missing'
# Fable step-8: with no saved card the Wallet row shows this plain line instead of Pay now.
assert 'payNowNoCard' in D['texts'], 'debtWallet.texts.payNowNoCard missing'
assert D['texts']['payNowNoCard']['en'] == 'Add a card to pay this now. It is also taken with your next ride paid by card.'
assert D['texts']['entryCardDebtPaid']['en'] == 'Paid with Movera credit: ride on {date}'
assert all('{date}' in D['texts']['entryCardDebtPaid'][l] for l in ('en', 'sv', 'fr'))
assert 'at most 5 DECLINED Pay now tries per rider in a rolling 24 hours' in D['payNow'] and '429 card_debt_too_many_tries' in D['payNow'] and 'before any Stripe call' in D['payNow']
for r in ('card_debt_not_found', 'card_debt_not_open', 'card_debt_disputed', 'card_debt_card_stopped', 'invalid_card_debt_retry', 'card_debt_too_many_tries'):
    assert r in D['errors'] and r in c['errors']['reason'], r
    assert set(D['errorTexts'][r]) == {'sv', 'fr', 'en'} and all(D['errorTexts'][r].values()), r
assert set(D['errors']) == set(D['errorTexts'])
S0 = D['settingsDefaults']
assert S0 == {'enabled': True, 'triesPerDay': 1, 'triesPerDayMax': 3, 'maxTries': 8, 'maxTriesMax': 8}
assert c['configDefaults']['cardDebtRetry'] == {'enabled': True, 'triesPerDay': 1, 'maxTries': 8}

# Reference rules (what the server and apps must do), replayed on fixtures/card_debt_wallet.json.
fx = json.load(open('fixtures/card_debt_wallet.json'))
assert fx['settings'] == c['configDefaults']['cardDebtRetry']
COUNTED = ('open', 'next_payment'); LISTED = ('open', 'next_payment', 'disputed')
def v(x): return tuple(map(int, x.split('.'))) if x else None
def end_of_ride(x):
    hold, final = x['hold'], x['final']
    if x.get('captureRefused'):  # the hold is gone / its capture refused: ONE off-session charge of the whole due
        return dict(captured=0, released=0, extraTried=[final], debt=final if x['extraTry'] != 'paid' else 0, triesCounted=0)
    cap = min(hold, final); extra = max(0, final - hold)
    tried = [extra] if extra else []          # one try of the FULL rest, never a smaller amount
    debt = extra if extra and x['extraTry'] != 'paid' else 0
    return dict(captured=cap, released=max(0, hold - final), extraTried=tried, debt=debt, triesCounted=0)
def shown(x):
    if x['contractVersion'] is None or v(x['contractVersion']) < (0, 18, 228):
        return dict(balance=x['real'], cardDebtTotal=None, listed=[])
    t = sum(d['amount'] for d in x['debts'] if d['status'] in COUNTED)   # a disputed debt is listed, not counted
    return dict(balance=x['real'] - t, cardDebtTotal=t or None, listed=[d['tripId'] for d in x['debts'] if d['status'] in LISTED])
def entry_kind(x):  # debtWallet.olderApps: an older app gets charge for a card_debt_paid wallet entry
    old = x['contractVersion'] is None or v(x['contractVersion']) < (0, 18, 228)
    return 'charge' if old and x['kind'] == 'card_debt_paid' else x['kind']
def credit_pays(x):
    real, out, entries = x['real'], [], []
    for d in sorted(x['debts'], key=lambda d: d['createdAt']):
        d = dict(tripId=d['tripId'], amount=d['amount'], status=d['status'], paidBy=None)
        if real > 0 and d['status'] in ('open', 'next_payment'):
            pay = min(real, d['amount']); real -= pay; d['amount'] -= pay
            entries.append(dict(kind='card_debt_paid', amount=-pay, tripId=d['tripId']))
            if d['amount'] == 0: d['status'], d['paidBy'] = 'paid', 'credit'
        out.append(d)
    return dict(real=real, debts=out, entries=entries)
def may_try(x):
    d, st = x['debt'], x['settings']
    if d['status'] not in ('open', 'next_payment'): return False
    if x['paymentMethodId'] in d['stoppedPaymentMethodIds']: return False
    if x['kind'] == 'pay_now': return True                    # on-session: no network guard, auth stop does not apply
    if x['paymentMethodId'] in d.get('offSessionStoppedPaymentMethodIds', []): return False
    g = x.get('cardOffSessionTries', {'last30Days': 0, 'last24Hours': 0})   # networkGuard (Visa / Mastercard)
    if g['last30Days'] >= 14 or g['last24Hours'] >= 9: return False
    if x['kind'] == 'daily':
        return st['enabled'] and d['status'] == 'open' and d['tries'] < st['maxTries'] and x['hoursSinceLastTry'] >= 24 / st['triesPerDay']
    return x['kind'] == 'next_ride' and x['method'] in ('card', 'apple_pay', 'google_pay')
def after_try(x):
    tries = x['before']['tries'] + 1
    if x['result'] == 'paid':
        return dict(status='paid', tries=tries, stopReason=None, stoppedPaymentMethodIds=[], offSessionStoppedPaymentMethodIds=[])
    hard = x['adviceCode'] if x['adviceCode'] in ADV else (x['declineCode'] if x['declineCode'] in HARD else None)
    if hard: return dict(status='next_payment', tries=tries, stopReason=hard, stoppedPaymentMethodIds=[x['paymentMethodId']], offSessionStoppedPaymentMethodIds=[])
    if x['declineCode'] in OFF: return dict(status='next_payment', tries=tries, stopReason=x['declineCode'], stoppedPaymentMethodIds=[], offSessionStoppedPaymentMethodIds=[x['paymentMethodId']])
    if tries >= x['maxTries']: return dict(status='next_payment', tries=tries, stopReason='max_tries', stoppedPaymentMethodIds=[], offSessionStoppedPaymentMethodIds=[])
    return dict(status=x['before']['status'], tries=tries, stopReason=None, stoppedPaymentMethodIds=[], offSessionStoppedPaymentMethodIds=[])
def pay_now_limit(x):  # debtWallet.payNow: at most 5 DECLINED Pay now tries per rider in a rolling 24 hours
    return 'card_debt_too_many_tries' if sum(1 for h in x['declinedHoursAgo'] if h < 24) >= 5 else 'allowed'
def booking(x):  # Q14: only the real (fee) balance counts toward maxRiderDebt, only for pay in car.
    return 'rider_debt_above_max' if x['method'] == 'cash' and -min(0, x['realBalance']) > x['maxRiderDebt'] else 'booked'
def pay(x):  # Q15: a pay-in-car trip never touches the card debt; the next in-app ride takes it as its own charge.
    fee = -min(0, x['realBalance'])
    if x['method'] == 'cash':
        return dict(cashToCollect=x['fare'] + fee, outstandingFee=fee, cardDebtAfter=x['cardDebt'], cardDebtCharged=0)
    return dict(cashToCollect=0, outstandingFee=fee, cardDebtAfter=0, cardDebtCharged=x['cardDebt'])
def refund(x):
    cut = min(x['debt'], x['refund']); left = x['debt'] - cut
    return dict(debt=left, status='open' if left else 'waived', backToCard=x['refund'] - cut)
for name, fn in (('endOfRide', end_of_ride), ('shownBalance', shown), ('entriesKind', entry_kind), ('creditPays', credit_pays), ('mayTry', may_try),
                 ('afterTry', after_try), ('payNowLimit', pay_now_limit), ('noBlock', booking), ('noCash', pay), ('refund', refund)):
    assert fx[name], name
    for x in fx[name]:
        assert fn(x) == x['expect'], (name, x['id'], fn(x))
assert any(x['extraTry'] == 'declined' and x['expect']['extraTried'] == [x['final'] - x['hold']] for x in fx['endOfRide']), 'W1 full rest only'
assert {x['kind'] for x in fx['mayTry']} == {'daily', 'next_ride', 'pay_now'}
assert {x['id'] for x in fx['mayTry']} >= {'auth-pay-now-same-card', 'auth-daily-same-card', 'auth-next-ride-same-card', 'guard-14-next-ride', 'guard-14-pay-now', 'guard-13-next-ride', 'guard-9-in-24h'}
assert {x['id'] for x in fx['shownBalance']} >= {'disputed-not-counted', 'disputed-plus-open'}
assert {x['id'] for x in fx['afterTry']} >= {'hard-stop-authentication-not-handled', 'hard-stop-pin-try-exceeded'} and any(x['declineCode'] == 'do_not_try_again' for x in fx['afterTry'])

# openapi
spec = yaml.safe_load(open('openapi.yaml'))
S, P = spec['components']['schemas'], spec['paths']
assert spec['info']['version'] == c['version']
CD = S['CardDebt']
assert CD['required'] == ['amount', 'tripId', 'status', 'createdAt', 'nextRetryAt'], 'CardDebt required unchanged (older apps)'
assert CD['properties']['status']['enum'] == ST
for f in ('tries', 'maxTries', 'lastTryAt', 'lastResult', 'stopReason', 'paymentMethodLast4'):
    assert f in CD['properties'] and f not in CD['required'], 'CardDebt.' + f
W = S['Wallet']['properties']
assert 'cardDebt' in W and 'cardDebt' not in S['Wallet']['required']
assert S['WalletCardDebt']['required'] == ['total', 'debts']
assert 'card_debt_paid' in S['WalletEntry']['properties']['kind']['enum']
assert 'cardDebt' in S['Quote']['properties'] and 'cardDebt' not in S['Quote'].get('required', [])
assert 'cardDebtRetry' in S['RiderAppConfig']['properties'] and 'debtRetry' not in S['CardPaymentsSettings']['properties']
R = S['CardDebtRetrySettings']['properties']
assert (R['triesPerDay']['minimum'], R['triesPerDay']['maximum'], R['triesPerDay']['default']) == (1, 3, 1)
assert (R['maxTries']['minimum'], R['maxTries']['maximum'], R['maxTries']['default']) == (1, 8, 8) and R['enabled']['default'] is True
pn = P['/rider/card-debts/{tripId}/pay']['post']
assert pn['x-actor'] == ['rider'] and {'$ref': '#/components/parameters/IdempotencyKey'} in pn['parameters'] and '402' in pn['responses']
assert S['PayCardDebtRequest']['required'] == ['paymentMethodId']
# Fable step-8 G1: the 3-D Secure intent answer carries the PUBLIC Stripe key (optional, additive; never a secret key).
CPI = S['CardPaymentIntentSecret']
assert CPI['required'] == ['paymentIntentId', 'clientSecret', 'status'] and 'publishableKey' in CPI['properties'], 'CardPaymentIntentSecret.publishableKey'
assert CPI['properties']['publishableKey']['pattern'] == '^pk_(test|live)_'
assert 'publishableKey' in D['payNow'] and 'never a secret key' in D['payNow']
dp = P['/admin/payments/card-debts/{tripId}/dispute']['post']
assert dp['x-permission'] == 'finance.edit' and S['CardDebtDisputeCommand']['required'] == ['disputed', 'reason']
ov = S['CardMoneyOverview']['properties']
assert 'negativeBalances' in ov and 'negativeBalances' not in S['CardMoneyOverview'].get('required', [])
di = ov['debts']['items']['properties']
for f in ('tries', 'stopReason', 'disputedReason', 'shownBalance'):
    assert f in di, 'admin debt ' + f
assert di['status']['enum'] == ST
assert S['CardDebtTry']['properties']['kind']['enum'] == ['daily', 'next_ride', 'pay_now']

t = open('CONTRACT.md', encoding='utf-8').read()
assert t.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.228 (DEBT-NEGATIVE-WALLET' in t + open('CHANGELOG.md', encoding='utf-8').read()  # v0.18.235 moved the note to CHANGELOG.md
assert t.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert '\nv0.18.224 (airport terminal pickup' in ch and '\nv0.18.224 (airport terminal pickup' not in t, 'the v0.18.224 note was moved by P1b (v0.18.226)'
assert '\nv0.4.3: ' in ch and '\nv0.4.3: ' not in t, 'v0.18.228 moved the v0.4.3 note to CHANGELOG.md'
assert 'the v0.4.3 note moved in v0.18.228' in t and any(x in t for x in ('except the v0.5.0 and v0.4.4 notes below.', 'except the v0.5.0 note below.', 'notes in v0.18.101).'))  # later versions move v0.4.4 / v0.5.0
print('v0.18.228 card debt as negative wallet + daily retry ok')
