#!/usr/bin/env python3
"""v0.18.263 (L-MOVED-PICKUP-TERMINAL): a moved pickup names its terminal as a booking does (server main, namedOnTrip)."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 263), c['version']
pm = c['pickupWaiting']['pickupMove']
t = pm['terminal']
for w in ('PATCH /trips/{tripId}', 'exactly where the trip has it', 'keeps the trip', '30 m', 'airport_point_invalid', '400 invalid_request',
          'label without a point is dropped', 'the pickup stays as it was', 'version'):
    assert w.lower() in t.lower(), w
assert 'distance check (pickup_move_too_far) comes before the terminal check' in t and 'terminal check comes before' not in t, 'order as on server main'
q = pm['terminalQuestions']
assert set(q) == {'words', 'fewMetres'}
for l in ('sv', 'fr', 'en'):
    assert l in q['words']['proposal'], l
assert 'not in texts' in q['words']['note']
assert 'terminalInvalid' not in pm['texts'], 'the words wait for their yes'
v = c['airportPickup']['validation']
old = c['textsBefore0_18_263']['airportPickup.validation']
assert v.startswith(old) and 'v0.18.263' in v[len(old):] and 'PATCH /trips/{tripId}' in v[len(old):]
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert 'airport_point_invalid' in o['paths']['/trips/{tripId}']['patch']['description'].split('v0.18.263', 1)[1]
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and 'v0.18.263 (' in md + ch and len(md.split('\n')) <= 1500
print('v0.18.263 moved pickup terminal: ok')
# Q82 (b), leading 18:34: the reason goes WITH the cancel call; the blocked rider's refresh is not opened.
cr = c['riderModeration']['limitedSession']['bookedRide']['cancelReason']
for w in ('Q82', 'WITH POST /trips/{tripId}/cancel', 'reasonCode', 'note', 'something_else', 'cancel-reason', 'not opened', 'no server change', 'nothing removed'):
    assert w.lower() in cr.lower(), w
assert 'POST /trips/{tripId}/cancel-reason' not in c['riderModeration']['limitedSession']['bookedRide']['open']
assert 'v0.18.263' in o['paths']['/trips/{tripId}/cancel-reason']['post']['description']
print('v0.18.263 cancel with its reason: ok')
# H's Q1 (L yes, A 18:47): the week call reaches the company payout by its own name.
wr = c['driverPayoutDetails']['weekRead']
wp = c['driverPayoutDetails']['weekReadPayee']
assert wr.startswith(c['textsBefore0_18_263']['driverPayoutDetails.weekRead']) and 'weekReadPayee' in wr
for w in ('payee=driver', 'payee=company', 'his own first', 'payout_not_found', 'nothing removed', 'Payout.payee', 'memberLines'):
    assert w.lower() in wp.lower(), w
ps = {p.get('name'): p for p in o['paths']['/driver/payouts/week']['get']['parameters'] if 'name' in p}
assert ps['payee']['in'] == 'query' and not ps['payee'].get('required') and ps['payee']['schema']['enum'] == ['driver', 'company']
print('v0.18.263 week call payee: ok')
# H2's proposal (L's two small points on the cleaning fee): cleaning money shown on its own.
S = o['components']['schemas']
pb = S['PayoutBreakdown']['properties']['cleaningFee']
assert 'cleaningFee' not in S['PayoutBreakdown']['required'] and 'cleaning_fee' in pb['description'] and 'not in rides' in pb['description']
assert 'cleaning_fee' in S['PayoutBreakdown']['properties']['rides']['description'].split('v0.18.263', 1)[1]
di = S['DriverIncomeTotals']['properties']['cleaningFees']
assert 'cleaningFees' not in S['DriverIncomeTotals']['required'] and 'netEarnings' in di['description']
assert 'cleaning_fee' in S['DriverIncomeTotals']['properties']['netEarnings']['description'].split('v0.18.263', 1)[1]
cm = c['cleaningClaims']['payoutViews']
for w in ('PayoutBreakdown.cleaningFee', 'DriverIncomeTotals.cleaningFees', 'only when not 0', 'not a CSV column', 'nothing removed'):
    assert w.lower() in cm.lower(), w
print('v0.18.263 cleaning money on its own lines: ok')
# Q81 (E, A 18:54): WalletEntry says how much of the fee is still owed after a debt payment.
we = S['WalletEntry']['properties']['debtLeft']
assert 'debtLeft' not in S['WalletEntry']['required'] and 'debt_paid' in we['description'] and 'card_debt_paid' in we['description']
dl = c['debtModel']['debtLeft'] if 'debtModel' in c else None
assert dl and all(w.lower() in dl.lower() for w in ('debt_paid', 'card_debt_paid', '0 = paid in full', 'absent', 'never on other kinds', 'Part of an unpaid fee paid', 'words are the app'))
print('v0.18.263 WalletEntry.debtLeft: ok')
# Owner decision 312 (A 19:01): a company member's paid cleaning fee goes to the company; no company: the driver; Movera nothing.
tb = c['textsBefore0_18_263']
for k in ('cleaningClaims.money', 'cleaningClaims.questions.payoutLine'):
    path = k.split('.'); cur = c
    for p in path: cur = cur[p]
    assert cur.startswith(tb[k]) and 'decision 312' in cur[len(tb[k]):], k
m = c['cleaningClaims']['money'][len(tb['cleaningClaims.money']):]
for w in ('company', 'no company', 'Movera takes nothing', 'companyPay'):
    assert w.lower() in m.lower(), w
print('v0.18.263 decision 312 words: ok')
