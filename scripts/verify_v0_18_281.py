#!/usr/bin/env python3
"""v0.18.281 (row L-DRIVER-BANK-IN-APP, contract line 11; owner's order 14:32; plan/reports/driver-bank/ORDER.md and L's seven
points as hard lines): the driver types his bank details in the app, stored by Movera in their own table, encrypted; masked
back; the admin sees them masked and one Super admin reveals one with a fresh code. Stores and shows only: moves no money,
marks nothing paid. The four points that hold before any zone goes typed are part of it (beforeTyped).
Owner questions kept OPEN with the strict default, except q9 (Tunisia: cash only, refused) and q15 (another holder name: refused until fixed). Technical only. Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 321), c['version']
d = c['driverBankDetails']
assert d['since'] == '0.18.332'
for k in ('note', 'mode', 'modeSwitch', 'driverRead', 'driverSave', 'reauth', 'recentContactChange', 'companyDriver', 'countries',
          'checks', 'holderName', 'hold', 'notices', 'adminRead', 'reveal', 'revealLimit', 'store', 'key', 'noDigits',
          'erase', 'paysNothing', 'stripeKept', 'oldApps', 'refusals', 'tests', 'ownerOpen', 'noWords', 'notTouched', 'defaults', 'beforeTyped'):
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
q = d['ownerOpen']
assert len(q) == 18 and all(t.startswith('OPEN') for k, t in q.items() if k not in ('q9_tunisia', 'q15_nameDiffers'))
assert q['q15_nameDiffers'].startswith('ANSWERED') and 'refused' in q['q15_nameDiffers']
assert '400 invalid_request, reason holder_name_differs, nothing stored' in d['holderName'] and 'holder_name_differs' in d['refusals']
assert 'saved and flagged' not in d['holderName']
t = d['refusalTexts']
assert t['status'].startswith('PROPOSED')
for who in ('own', 'company'):
    assert sorted(t[who]) == ['en', 'fr', 'sv'] and all('{first} {last}' in v for v in t[who].values()), who
assert 'company: PROPOSED, NOT IN USE' in t['status'] and 'whose:own' in t['status'] and 'l’entreprise' in t['company']['fr'] and "l'" not in t['company']['fr']
assert 'A) ANSWERED' in q['q18_names'] and 'never sent today' in d['holderName']
assert '0249' in d['store']
assert q['q9_tunisia'].startswith('ANSWERED') and 'cash only' in q['q9_tunisia'] and 'refused' in q['q9_tunisia']
assert 'bankDetails' in c['configDocs']['keptKeys']['driver_app_config'], 'kept key'
assert 'arriveWide' not in c
# the Stripe bank hold and the payout switch keep their texts
assert c['payoutHold']['bankChange']['since'] == '0.18.226' and c['bankPayouts']['since'] == '0.18.271'
f = d['beforeTyped']
for k in ('revealShowsHold', 'oneWayOnly', 'keyedHash', 'recentChangeAlert'):
    assert f[k], k
for t in ('holdUntil', 'nameDiffers', 'payoutHold', 'manualHold', 'manual payoutHold'):
    assert t in f['revealShowsHold'], t
for t in ('typed', 'no Connect transfer', 'bankPayouts.on', 'active Stripe', 'also when bankPayouts.on is true', 'Red test by name'):
    assert t in f['oneWayOnly'], t
for t in ('HMAC-SHA-256', 'never a plain hash', 'key'):
    assert t in f['keyedHash'], t
for t in ('alert', 'OLD phone', 'OLD verified e-mail', 'bank_details.save_refused', 'nothing stored'):
    assert t in f['recentChangeAlert'], t
assert 'keyed hash of the body' in d['noDigits']
for t in ('holdUntil', 'manualHold', 'nameDiffers'):
    assert t in d['reveal'], t
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
P, S = o['paths'], o['components']['schemas']
assert set(P['/driver/bank-details']) >= {'get', 'put'}
assert 'get' in P['/admin/drivers/{driverId}/bank-details'] and 'post' in P['/admin/drivers/{driverId}/bank-details/reveal']
db = S['DriverBankDetails']['properties']
assert not any(k in db for k in ('iban', 'accountNumber', 'clearingNumber')), 'driver read is masked'
u = S['DriverBankDetailsUpdate']
assert u['properties']['se']['$ref'].endswith('/SwedishBankAccountNumbers') and u['properties']['iban']['$ref'].endswith('/IbanBankAccountNumbers')
_rv = ['kind', 'holderName', 'se', 'iban', 'revealedAt', 'changedAt', 'holdUntil', 'manualHold', 'nameDiffers']
assert sorted(S['BankDetailsReveal']['properties']) == sorted([*_rv, 'state'])  # + state in v0.18.332 (driverBankDetails.review)
R = o['components']['schemas']['BankDetailsReveal']
for k in ('holdUntil', 'nameDiffers', 'manualHold'):
    assert k in R['properties'], k
assert 'nameDiffers' in R['required']
assert S['DriverAppConfig']['properties']['bankDetails']['properties']['mode']['enum'] == ['stripe', 'typed']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.281 (DRIVER BANK DETAILS TYPED IN THE APP' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.281 driver bank details typed in the app (stores and shows only; owner questions open): ok')
