#!/usr/bin/env python3
"""v0.18.275 (L on 0.18.274 79f9faca, four points before any zone goes typed, via session A 14:40): the reveal answer carries
holdUntil and nameDiffers; a typed zone sends no Connect transfer (one way only); the idempotency row keeps a KEYED hash; a save
refused for a recent contact change alerts the admins and the old contact. The 0.18.274 texts stay. Technical only.
Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 275), c['version']
d = c['driverBankDetails']
assert d['since'] == '0.18.274' and d['reveal'].startswith('POST /admin/drivers/{driverId}/bank-details/reveal')
assert 'hash of the body' in d['noDigits']  # 0.18.274 text kept
f = d['fixes275']
for k in ('revealShowsHold', 'oneWayOnly', 'keyedHash', 'recentChangeAlert'):
    assert f[k].startswith('v0.18.275'), k
for t in ('holdUntil', 'nameDiffers', 'payoutHold', 'manualHold', 'manual payoutHold'):
    assert t in f['revealShowsHold'], t
for t in ('typed', 'no Connect transfer', 'bankPayouts.on', 'active Stripe', 'Red test by name'):
    assert t in f['oneWayOnly'], t
for t in ('HMAC-SHA-256', 'never a plain hash', 'key'):
    assert t in f['keyedHash'], t
for t in ('alert', 'OLD phone', 'OLD verified e-mail', 'bank_details.save_refused', 'nothing stored'):
    assert t in f['recentChangeAlert'], t
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
R = o['components']['schemas']['BankDetailsReveal']
for k in ('holdUntil', 'nameDiffers', 'manualHold'):
    assert k in R['properties'], k
assert 'nameDiffers' in R['required']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.275 (BANK DETAILS: FOUR FIXES BEFORE TYPED' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.275 bank details: reveal shows the hold, one way only, keyed hash, recent-change alert: ok')
