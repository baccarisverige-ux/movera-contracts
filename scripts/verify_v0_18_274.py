#!/usr/bin/env python3
"""v0.18.274 (row L-DRIVER-BANK-IN-APP, contract line 11; owner's order 14:32; plan/reports/driver-bank/ORDER.md and L's seven
points as hard lines): the driver types his bank details in the app, stored by Movera in their own table, encrypted; masked
back; the admin sees them masked and one Super admin reveals one with a fresh code. Stores and shows only: moves no money,
marks nothing paid. Owner questions kept OPEN with the strict default. Technical only. Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 274), c['version']
d = c['driverBankDetails']
assert d['since'] == '0.18.274'
for k in ('note', 'mode', 'modeSwitch', 'driverRead', 'driverSave', 'reauth', 'recentContactChange', 'companyDriver', 'countries',
          'checks', 'holderName', 'hold', 'notices', 'adminRead', 'reveal', 'revealLimit', 'store', 'key', 'noDigits',
          'erase', 'paysNothing', 'stripeKept', 'oldApps', 'refusals', 'tests', 'ownerOpen', 'noWords', 'notTouched', 'defaults'):
    assert k in d, k
assert 'driver_payout_accounts' in d['store'] and 'NEVER' in d['store']
assert 'moves no money' in d['paysNothing'] and 'marks nothing paid' in d['paysNothing']
assert '403 reauth_required' in d['reauth']
assert '409 conflict, reason recent_contact_change' in d['recentContactChange']
assert 'OLD phone' in d['notices'] and 'OLD verified e-mail' in d['notices']
assert 'pending payout above 0' in d['hold']
for t in ('fresh second factor', 'adminTwoFactor.freshCode', 'super_admin_only', 'no-store', 'bank_details.reveal'):
    assert t in d['reveal'], t
assert '429 rate_limited, reason reveal_limit' in d['revealLimit']
for t in ('keyId', '503 unavailable, reason bank_storage_unavailable', 'backup'):
    assert t in d['key'], t
for t in ('request body', 'idempotency', 'audit', 'notices', 'crash'):
    assert t in d['noDigits'], t
assert d['defaults'] == {'mode': 'stripe', 'countries': ['SE', 'FR'], 'recentChangeHours': 72, 'revealPerHour': 10, 'revealAlertCount': 5}
assert c['configDefaults']['bankDetails'] == {'mode': 'stripe'}
assert len(d['ownerOpen']) == 17 and all(q.startswith('OPEN') for q in d['ownerOpen'].values())
# the Stripe bank hold and the payout switch keep their texts
assert c['payoutHold']['bankChange']['since'] == '0.18.226' and c['bankPayouts']['since'] == '0.18.271'
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
P, S = o['paths'], o['components']['schemas']
assert set(P['/driver/bank-details']) >= {'get', 'put'}
assert 'get' in P['/admin/drivers/{driverId}/bank-details'] and 'post' in P['/admin/drivers/{driverId}/bank-details/reveal']
db = S['DriverBankDetails']['properties']
assert not any(k in db for k in ('iban', 'accountNumber', 'clearingNumber')), 'driver read is masked'
u = S['DriverBankDetailsUpdate']
assert u['properties']['se']['$ref'].endswith('/SwedishBankAccountNumbers') and u['properties']['iban']['$ref'].endswith('/IbanBankAccountNumbers')
_rv274 = ['kind', 'holderName', 'se', 'iban', 'revealedAt']
# v0.18.275 (L 1) adds exactly these four to the reveal answer; nothing else may be added or taken away.
_rv = _rv274 + (['changedAt', 'holdUntil', 'manualHold', 'nameDiffers'] if tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 275) else [])
assert sorted(S['BankDetailsReveal']['properties']) == sorted(_rv)
assert S['DriverAppConfig']['properties']['bankDetails']['properties']['mode']['enum'] == ['stripe', 'typed']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.274 (DRIVER BANK DETAILS TYPED IN THE APP' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.274 driver bank details typed in the app (stores and shows only; owner questions open): ok')
