# v0.18.226 part (payment builder P1, step 4 part A: fix plan 13b, owner Q5 + P1 4a): second approver for admin refunds
# (contract.json#adminApproval). Run by scripts/verify_v0_18_226.py from the repository root; fails on any missing key.
import json, os, yaml
assert os.path.isfile('contract.json') and os.path.isfile('openapi.yaml'), 'run from the contracts repository root'
c = json.load(open('contract.json'))
spec = yaml.safe_load(open('openapi.yaml'))
S, Pa = spec['components']['schemas'], spec['paths']
A = c['adminApproval']
assert A['since'] == '0.18.226'
for k in ('note', 'scope', 'compare', 'setting', 'failClosed', 'held', 'approve', 'selfApproval', 'requester', 'audit', 'deploy'):
    assert isinstance(A[k], str) and A[k], k
assert 'START ON' in A['note'] and '2 000 kr (SEK 200000)' in A['setting'] and '180 EUR (EUR 18000)' in A['setting']
assert 'TOTAL on that trip' in A['compare'] and 'held at every amount' in A['failClosed'] and 'ADMIN_TEST_EMAIL' in A['selfApproval']
assert 'exactly once' in A['approve'] and 'append-only' in A['audit'] and 'ADMIN_TOTP_KEY' in A['deploy']
assert set(A['settingInfo']) == {'what', 'default', 'range', 'who', 'effect', 'audit'}
for r in ('second_factor_required', 'own_request', 'pending'):
    for lang in ('en', 'sv', 'fr'):
        assert A['errorTexts'][r][lang], (r, lang)
for p in ('/admin/trips/{tripId}/refund', '/admin/refunds/{refundId}/paid', '/admin/riders/{riderId}/fees/{tripId}/stripe-refund'):
    assert '202' in Pa[p]['post']['responses'], p
assert 'get' in Pa['/admin/payments/second-approval'] and 'put' in Pa['/admin/payments/second-approval']
assert 'amount' in S['Approval']['properties'] and set(S['AdminApprovalSettingCommand']['required']) == {'on', 'maxMinor', 'reason'}
B = A['partB']
assert set(B['actions']) == {'walletCredit', 'payoutByHand', 'payoutRun', 'payoutAdjustment', 'driverPay', 'driverBonus', 'reverseNoShow'}
assert 'admin_update_required' in B['aware'] and 'payout_changed' in B['actions']['payoutByHand'] and 'run_changed' in B['actions']['payoutRun']
assert 'TND 600000' in A['setting'] and 'mark a payout as paid' in B['notCounted'] and 'reload the panel' in B['releaseNote']
assert 'run { count, total' in B['queueRun'] and 'run' in S['Approval']['properties'], 'queue run'
for r in ('admin_update_required', 'payout_changed', 'run_changed'):
    for lang in ('en', 'sv', 'fr'):
        assert A['errorTexts'][r][lang], (r, lang)
for p in ('/admin/riders/{riderId}/wallet-credit', '/admin/payouts', '/admin/payouts/runs/approve', '/admin/drivers/{driverId}/payout-adjustments', '/admin/trips/{tripId}/adjust', '/admin/trips/{tripId}/driver-pay', '/admin/trips/{tripId}/driver-bonus', '/admin/trips/{tripId}/reverse-no-show', '/admin/trips/{tripId}/refund', '/admin/refunds/{refundId}/paid', '/admin/riders/{riderId}/fees/{tripId}/stripe-refund'):
    o = Pa[p]['post']
    name = o['requestBody']['content']['application/json']['schema']['$ref'].split('/')[-1]
    assert 'approvalAware' in S[name]['properties'] and '202' in o['responses'], p
print('v0.18.226 part admin_approval ok')
