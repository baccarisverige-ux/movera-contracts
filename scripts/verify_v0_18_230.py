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
assert '\nv0.18.230 (B4 WALLET RECEIPT CARD' in md + open('CHANGELOG.md', encoding='utf-8').read()  # v0.18.237 moved the note
print('v0.18.230 B4 wallet receipt card ok')

# v0.18.230 L-ERASED-DEBT-WRITEOFF (owner answer A; owner 2026-12-19 "14 days (Recommended)", "Build now (Recommended)"):
# a card debt of an ERASED rider finishes its daily tries, then the server writes it off (status written_off) so the card
# data can be deleted. No notice to the erased rider. Additive: one status, two optional admin fields. Fails before WO-C.
from datetime import datetime, timedelta
D = c['debtWallet']
assert D['statuses'][:5] == ['open', 'next_payment', 'disputed', 'paid', 'waived'], 'released statuses kept in order'
assert D['statuses'][5:] == ['written_off'], 'written_off added once, at the end'
E = D['erasedRider']
assert E['since'] == '0.18.230' and E['writeOffDays'] == 14
assert 'greatest(erased_at, coalesce(last_try_at, created_at))' in E['clock'] and '14' in E['clock']
for w in ('(a) status next_payment', '(b) status open and tries >= maxTries', '(c) status open and no try can ever happen', '(d) status open and the day-N clock', 'TEMPORARY block', 'card op'):
    assert w in E['when'], w
for w in ('disputed', 'erased_disputed:<debtId>', 'no person data', 'not erased'):
    assert w in E['notWrittenOff'], w
for w in ("written_off_by = 'system:erased_rider'", "WHERE status IN ('open', 'next_payment')", 'Idempotent', 'card_debt.write_off', 'adminId null'):
    assert w in E['change'], w
assert 'no notifications row' in E['tries'] and 'up to cardDebtRetry.maxTries' in E['tries']
assert 'detaches' in E['afterWriteOff'] and 'counts as done' in E['afterWriteOff'] and '409 card_debt_not_open' in E['afterWriteOff']
assert 'card_debt.paid_after_write_off' in E['lateTry'] and 'never dropped' in E['lateTry']
assert 'never counted and never listed for the rider' in E['rider']
assert 'writtenOffAt' in E['adminView'] and 'writtenOffBy' in E['adminView'] and 'read only' in E['adminView']
assert set(E['adminLabel']) == {'en', 'sv', 'fr'} and E['adminLabel']['en'] == 'Written off'
assert 'kept_debts' in E['keptDebts']
MB = c['moneyBase']['debtWrittenOff']
assert "a written-off card debt lowers what Movera collected; never the driver's money" in MB
# openapi: status enums carry written_off; admin row gains two optional fields; nothing removed, required lists unchanged.
CD = S['CardDebt']
assert CD['properties']['status']['enum'] == D['statuses'] and 'written_off' not in CD['required']
assert 'erasedRider' in CD['properties']['status']['description']
DI = S['CardMoneyOverview']['properties']['debts']['items']
assert DI['properties']['status']['enum'] == D['statuses']
for f in ('writtenOffAt', 'writtenOffBy'):
    assert f in DI['properties'] and f not in DI['required'], f
assert DI['properties']['writtenOffBy']['type'] == ['string', 'null']
assert ['tripId', 'riderId', 'amount', 'status', 'retries', 'nextRetryAt', 'createdAt', 'paidAt'] == DI['required']
assert S['WalletCardDebt']['properties']['total']['description'].count('written_off') >= 1
# Fixture: the write-off decision, replayed.
FX = json.load(open('fixtures/card_debt_wallet.json'))['erasedWriteOff']
T = lambda t: datetime.fromisoformat(t.replace('Z', '+00:00')) if t else None
def decide(x):
    if not x['erased']:
        return dict(writtenOff=False, reason=None, alert=None)
    if x['status'] == 'disputed':
        return dict(writtenOff=False, reason=None, alert='erased_disputed:' + x['debtId'])
    if x['status'] not in ('open', 'next_payment') or x['cardOpPending']:
        return dict(writtenOff=False, reason=None, alert=None)
    if x['status'] == 'next_payment' and not x.get('waitsForRider'):  # v0.18.316 erasedRider.walletRide
        r = 'next_payment'
    elif x['tries'] >= x['maxTries']:
        r = 'max_tries'
    elif x['paymentMethodId'] is None:
        r = 'no_card'
    elif T(x['now']) >= max(T(x['erasedAt']), T(x['lastTryAt']) or T(x['createdAt'])) + timedelta(days=E['writeOffDays']):
        r = 'day_14'
    else:
        r = None
    return dict(writtenOff=r is not None, reason=r, alert=None)
assert {x['expect']['reason'] for x in FX['cases']} >= {'next_payment', 'max_tries', 'no_card', 'day_14', None}
for x in FX['cases']:
    assert decide(x) == x['expect'], x['id']
    if x['expect']['writtenOff']:
        assert x['expect']['reason'] and x['erased']
L = FX['lateTry']
assert L['before']['status'] == 'written_off' and L['tryResult'] == 'paid'
assert L['expect']['status'] == 'paid' and L['expect']['writtenOffAt'] == L['before']['writtenOffAt'] and L['expect']['audit'] == 'card_debt.paid_after_write_off'
R = FX['riderView']
counted = [d for d in R['debts'] if d['status'] in ('open', 'next_payment')]
listed = [d['tripId'] for d in R['debts'] if d['status'] in ('open', 'next_payment', 'disputed')]
assert R['expect']['cardDebtTotal'] == sum(d['amount'] for d in counted) and R['expect']['listed'] == listed
assert 'written_off' in {d['status'] for d in R['debts']} and all(d['tripId'] not in listed for d in R['debts'] if d['status'] == 'written_off')
assert '**ERASED DEBT WRITE-OFF**' in md + open('CHANGELOG.md', encoding='utf-8').read() and 'debtWallet.erasedRider' in md + open('CHANGELOG.md', encoding='utf-8').read()
# Fable fix list on daa6e01e: F1 the admin card box (CardPaymentState) carries the raw debt status; F2 the older-admin
# sentence; N1 the late paid try keeps the money; fr label.
CPD = S['CardPaymentState']['properties']['debt']['oneOf'][0]
assert CPD['properties']['status']['enum'] == ['open', 'next_payment', 'paid', 'waived', 'disputed', 'written_off']
assert CPD['required'] == ['amount', 'status'] and CPD['additionalProperties'] is False
assert set(CPD['properties']['status']['enum']) == set(D['statuses']), 'every debt status can reach the admin card box'
assert 'CardPaymentState' in E['adminView']
NEW_OLD_ADMIN = "an older admin leaves the row out and does not show the trip's card box (no crash, read only)"
assert NEW_OLD_ADMIN in E['adminView']
_oa = open('openapi.yaml', encoding='utf-8').read()
assert 'empty status cell' not in json.dumps(c) and 'empty status cell' not in _oa.replace('\n', ' ')
assert 'empty status' not in ' '.join(_oa.split()), 'old sentence gone from openapi'
assert 'the money is kept, no refund' in E['lateTry']
assert E['adminLabel'] == {'en': 'Written off', 'sv': 'Avskriven', 'fr': 'Passée en pertes'}
print('v0.18.230 erased debt write-off ok')
