#!/usr/bin/env python3
"""v0.18.272 (L on 0.18.271 7dbceb51, CRITICAL, via session A 13:12): the SERVER refuses any change of a zone's
DriverAppConfig.bankPayouts.on that is not sent by a Super admin with a fresh second factor, on every path that writes the
live value (draft save, publish, restore, use-standard), and records who did it. Technical only (no sentence for a person).
The 0.18.271 texts stay. Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 272), c['version']
bp = c['bankPayouts']
# contract.json#bankPayouts as it stood at 0.18.271 (7dbceb51): every key keeps its text.
for k in ('since', 'note', 'zoneSwitch', 'off', 'inFlight', 'balance', 'on', 'driverView', 'notTouched', 'press', 'oldServers', 'noWords'):
    assert k in bp, k
assert bp['since'] == '0.18.271' and bp['press'].startswith('Who may turn it on is the admin part')
w = bp['whoMayChange']
assert w.startswith('v0.18.272') and 'NEXT version' not in w
for t in ('Super admin', '403 forbidden', 'super_admin_only', 'nothing is saved', 'PUT /admin/config/driver_app_config',
          'POST /admin/config/driver_app_config/publish', '/restore', '/use-standard', 'either way', 'hidden button'):
    assert t in w, t
f = bp['freshCode']
for t in ('totpCode', 'recoveryCode', 'adminTwoFactor.freshCode', 'totp_not_enrolled', 'invalid_totp_code', 'sign_in_locked'):
    assert t in f, t
a = bp['audit']
for t in ('payout.bank_payouts_switch', 'adminId', 'zoneId', 'before', 'after', 'reason', 'never an amount'):
    assert t in a, t
assert 'driver_app_config' in bp['otherFields']
assert '409 conflict, reason bank_payouts_publish_only' in w
for n in ('UseStandardCommand', 'ConfigRestoreCommand'):
    assert 'totpCode' not in json.dumps(yaml.safe_load(open('openapi.yaml', encoding='utf-8'))['components']['schemas'][n]), n
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = o['components']['schemas']
for n in ('ConfigPublishCommand', 'ConfigDraftUpdate'):
    assert 'totpCode' in S[n]['properties'] and 'recoveryCode' in S[n]['properties'], n
    assert 'totpCode' not in S[n].get('required', []), n
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.272 (BANK PAYOUTS SWITCH: SUPER ADMIN ONLY' in notes
print('v0.18.272 bank payouts switch: Super admin with a fresh code only, audited: ok')
