#!/usr/bin/env python3
# v0.18.225 (DRIVER-WALLET-PAYOUT-DETAILS, owner 2026-12-14; driver Movera-driver-app#761, admin
# Admin-panel-movera-dispatch#454): Payout.breakdown / Payout.adjustments / Payout.payoutDueLocal, GET /driver/payouts/week,
# POST /admin/drivers/{driverId}/payout-adjustments (contract.json#driverPayoutDetails, openapi part 2330). Fails before
# v0.18.225, passes here.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 225), 'version 0.18.225 or later'
D = c['driverPayoutDetails']
assert D['since'] == '0.18.225'
for k in ('note', 'fields', 'breakdown', 'sum', 'debt', 'adjustments', 'disputes', 'payoutDueLocal', 'weekRead', 'adminList', 'adminAdjust', 'reasons'):
    assert isinstance(D[k], str) and D[k], k
assert set(D['apps']) == {'driver', 'admin', 'server', 'rider'}
assert 'never in both' in D['breakdown'] and 'moveraGets = Payout.summary.moveraGets' in D['breakdown']
assert 'never also counted from card_transfer_items.forfeited_minor' in D['disputes'] and 'never also in rides' in D['disputes']
assert "dsp_' + disputeId" in D['disputes'] and "_held'" in D['disputes'] and 'Only the driver' in D['disputes']
for st in ('carried', 'fromLastWeek', 'settled'):
    assert st + ' = ' in D['debt'], st
assert 'Order when several apply: carried, then fromLastWeek, then settled' in D['debt']
assert 'Idempotency-Key required' in D['adminAdjust'] and 'finance.edit' in D['adminAdjust'] and 'driver.payout_adjustment' in D['adminAdjust'] and 'NEXT payout' in D['adminAdjust']
for r in ('reason_required', 'invalid_amount', 'unknown_currency', 'trip_not_found', 'driver_not_found', 'zone_out_of_scope'):
    assert r in D['adminAdjust'], r
assert 'Kortbetalning bestriden' in D['adjustments'] and 'Card payment disputed' in D['adjustments'] and 'Paiement par carte contest' in D['adjustments']
assert 'payout_not_found' in D['weekRead'] and 'YYYY-MM-DDTHH:MM' in D['payoutDueLocal']

spec = yaml.safe_load(open('openapi.yaml'))
S, Pa = spec['components']['schemas'], spec['paths']
assert spec['info']['version'] == c['version'], 'openapi version'
P = S['Payout']
for f in ('breakdown', 'adjustments', 'payoutDueLocal', 'paidAt'):
    assert f in P['properties'] and f not in P['required'], 'Payout.' + f + ' optional'
B = S['PayoutBreakdown']
# v0.18.263 (cleaningClaims.payoutViews) adds the optional cleaningFee after held; the list is fixed before it.
_later = ['cleaningFee'] if tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 263) else []
assert list(B['properties']) == ['rides', 'tips', 'ridesAndTips', 'other', 'cashReceived', 'debt', 'moveraGets', 'held'] + _later and B['additionalProperties'] is False
assert B['required'] == ['rides', 'tips', 'ridesAndTips', 'cashReceived', 'moveraGets']
assert S['PayoutDebt']['required'] == ['amount', 'state'] and sorted(S['PayoutDebt']['properties']['state']['enum']) == ['carried', 'fromLastWeek', 'settled']
A = S['PayoutAdjustment']
assert A['required'] == ['adjustmentId', 'type', 'label', 'amount', 'createdAt'] and A['properties']['type']['enum'] == ['dispute', 'bonus', 'correction']
for f in ('tripId', 'tripDate', 'payoutId'):
    assert f in A['properties'] and f not in A['required'], f
w = Pa['/driver/payouts/week']['get']
assert w['x-actor'] == ['driver'] and w['responses']['200']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/Payout'}
ps = {p['name']: p for p in w['parameters'] if 'name' in p}
assert ps['periodStart']['required'] is True and ps['currency']['required'] is False
a = Pa['/admin/drivers/{driverId}/payout-adjustments']['post']
assert a['x-permission'] == 'finance.edit' and {'$ref': '#/components/parameters/IdempotencyKey'} in a['parameters'] and '201' in a['responses']
cmd = S['PayoutAdjustmentCommand']
assert cmd['required'] == ['type', 'amount', 'reason'] and (cmd['properties']['reason']['minLength'], cmd['properties']['reason']['maxLength']) == (3, 300)
assert 'driverPayoutDetails' in Pa['/admin/payouts']['get']['description']

# Reference: the breakdown of the driver PR's example weeks follows the sum rule.
def week(rides, tips, other, cash, debt, amount):
    rt = rides + tips
    settled = debt[0] if debt and debt[1] == 'settled' else 0
    return rt + (other or 0) - cash + settled == amount
assert week(51500, 5000, 2000, 35600, (0, 'settled'), 22900)
assert week(0, 0, -3000, 0, None, -3000)
assert not week(98000, 0, None, 110000, (-12000, 'carried'), 0), 'a carried debt is not inside Payout.amount'
t = open('CONTRACT.md', encoding='utf-8').read()
assert t.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.225 (DRIVER-WALLET-PAYOUT-DETAILS' in t + open('CHANGELOG.md', encoding='utf-8').read()  # v0.18.230 moved the note to CHANGELOG.md
assert '\nv0.18.220 (silent while online' in open('CHANGELOG.md', encoding='utf-8').read() and '\nv0.18.220 (silent while online' not in t
assert t.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.225 driver payout details ok')
