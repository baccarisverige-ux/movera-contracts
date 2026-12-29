#!/usr/bin/env python3
# v0.18.261 (leading session 2026-12-23 17:27): L-VOUCHER-ONE-ADMIN (second approval over the maximum, pause, start again, end)
# and L-CREDIT-FAKE-RIDE (the rider-driver pairs report shows the wallet part and a same-person sign; no new switch).
import json, yaml
c = json.load(open('contract.json'))
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
api = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S, P = api['components']['schemas'], api['paths']
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 261)
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.261 (' in md + ch
v = c['promotions']['vouchers']
for k in ('secondApproval', 'stop', 'questions'):
    assert k in v, k
sa = v['secondApproval']
assert 'money.voucher_create' in sa and 'min(amountMinor × maxUsesTotal, budgetMinor)' in sa and 'adminApproval' in sa and 'only when approved' in sa
assert 'voucherCreate' not in c['adminApproval']['partB']['actions'], 'the 0.18.226 list stays as it is'
assert 'no window' in sa and "code's country" in sa
st = v['stop']
for w in ('POST /admin/vouchers/{voucherId}/pause', 'POST /admin/vouchers/{voucherId}/resume', 'POST /admin/vouchers/{voucherId}/end',
          'riders.promotions.start', 'never taken back', 'promotions are switched off', 'reason (3-300', 'version_mismatch', 'voucher_ended'):
    assert w in st, w
for verb, body in (('pause', 'VoucherStepCommand'), ('resume', 'VoucherStepCommand'), ('end', 'VoucherEndCommand')):
    op = P['/admin/vouchers/{voucherId}/' + verb]['post']
    # v0.18.343 round 2 (promotions.vouchers.moneyRules.permission): finance.edit, was riders.promotions.start.
    assert op['x-permission'] == 'finance.edit' and op['x-actor'] == ['admin']
    assert op['requestBody']['content']['application/json']['schema']['$ref'].endswith('/' + body)
    assert any(x.get('$ref', '').endswith('/IdempotencyKey') for x in op['parameters'])
assert S['VoucherEndCommand']['properties']['reason']['minLength'] == 3 and S['VoucherEndCommand']['properties']['reason']['maxLength'] == 300
vc = S['VoucherCreate']['properties']
assert 'approvalAware' in vc and 'secondFactor' in vc and 'approvalAware' not in S['VoucherCreate']['required']
assert '202' in P['/admin/vouchers']['post']['responses']
assert S['Voucher']['properties']['status']['enum'] == ['running', 'paused', 'ended'], 'no new state'
pr = S['CreditPairRow']['properties']
for o in ('walletPaid', 'walletTrips', 'samePerson'):
    assert o in pr and o not in S['CreditPairRow']['required'], o
assert pr['samePerson']['enum'] == ['same_phone', 'same_account', 'same_device', 'none']
g = P['/admin/finance/credit-pairs']['get']
assert 'samePerson' in {x.get('name') for x in g['parameters']}
fr = c['moveraCredit']['pairsSamePerson']
assert 'whatever the threshold' in fr and 'no new switch' in fr and 'never stops a ride' in fr and 'whole wallet part' in fr
print('v0.18.261 voucher stop and second approval, pairs report: ok')
