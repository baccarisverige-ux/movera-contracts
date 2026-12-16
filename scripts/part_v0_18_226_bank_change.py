# v0.18.226 part (payment builder P1, step 2: fix plan 12, owner Q4 2026-12-16): a driver's bank change pauses his
# payouts (contract.json#payoutHold.bankChange). Run by scripts/verify_v0_18_226.py from the repository root; fails on
# any missing key (never passes silently).
import json, os, yaml
assert os.path.isfile('contract.json') and os.path.isfile('openapi.yaml'), 'run from the contracts repository root'
c = json.load(open('contract.json'))
spec = yaml.safe_load(open('openapi.yaml'))
S, Pa = spec['components']['schemas'], spec['paths']
B = c['payoutHold']['bankChange']
assert B['since'] == '0.18.226' and B['defaults'] == {'hours': 72, 'hoursMin': 0, 'hoursMax': 168}, 'owner Q4: 72 h, 0 = off'
for k in ('note', 'detect', 'firstBank', 'payable', 'markPaidByHand', 'notices', 'driverApp', 'admin', 'setting', 'storage'):
    assert isinstance(B[k], str) and B[k], k
for w in ('account.external_account.created', 'fingerprint', 'default_for_currency', 'same fingerprint'):
    assert w in B['detect'], w
assert 'ACTIVE account = a change' in B['firstBank'] and 'pending' in B['firstBank']
for w in ('transfer', 'release of held driver shares', 'row lock', "manual hold"):
    assert w in B['payable'], w
assert 'confirmBankHold' in B['markPaidByHand'] and 'bank_hold_active' in B['markPaidByHand']
assert 'VERIFIED' in B['notices'] and '3 tries' in B['notices'] and "never the old bank's digits" in B['notices']
for lang in ('en', 'sv', 'fr'):
    assert '{last4}' in B['noticeTexts']['body'][lang] and '{until}' in B['noticeTexts']['body'][lang], lang
    assert B['noticeTexts']['title'][lang] and '{until}' in B['driverAppTexts']['paused'][lang], lang
    for r in ('bank_hold_not_found', 'bank_hold_active'):
        assert B['errorTexts'][r][lang], (r, lang)
assert 'erase' in B['storage'] and 'never logged' in B['storage']
assert set(S['DriverBankHold']['required']) == {'until', 'newLast4'}
assert 'bankHold' in S['DriverPayoutAccount']['properties'] and 'bankHold' not in S['DriverPayoutAccount'].get('required', [])
assert 'bankHold' in S['Driver']['properties'] and 'payoutHold' in S['Driver']['properties']
assert 'confirmBankHold' in S['PayoutPaidCommand']['properties']
r = Pa['/admin/drivers/{driverId}/bank-hold/release']['post']
assert r['x-permission'] == 'finance.edit' and S['AdminBankHoldRelease']['required'] == ['reason']
g, p = Pa['/admin/payments/bank-change-hold']['get'], Pa['/admin/payments/bank-change-hold']['put']
assert g['x-permission'] == 'finance.read' and p['x-permission'] == 'settings.publish'
sp = B['stripePayouts']
for w in ('MANUAL', 'BEFORE', 'never assumed', 'ORIGINAL', 'Not covered', 'already paid out', 'never touch', 'erase', 'pending', 'pausing | manual | restoring', 'new idempotency key', 'stored on the server BEFORE manual is sent', 'first stored read wins', 'nothing is defaulted', 'account.updated'):
    assert w in sp, ('stripePayouts', w)
assert S['AdminStripePayouts']['properties']['state']['enum'] == ['pausing', 'manual', 'restoring'] and 'stripePayouts' in S['Driver']['properties']
assert c['payoutHold']['note'].startswith("v0.18.29 A2"), 'payoutHold.note untouched'
print('v0.18.226 part bank_change ok')
