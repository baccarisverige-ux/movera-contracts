#!/usr/bin/env python3
"""v0.18.301 (R10): the payout pause after a bank change is made shorter, or ended early for one driver, only by a Super
admin with a fresh second factor and a reason, audited; the same rule and the same reason names as bankPayouts (v0.18.272).
Longer or equal stays as it was. The older texts stay at their start. Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 301), c['version']
b = c['payoutHold']['bankChange']
assert b['since'] == '0.18.226' and b['defaults'] == {'hours': 72, 'hoursMin': 0, 'hoursMax': 168}
old = c['textsBefore0_18_301']
for k in ('admin', 'setting'):
    was = old['payoutHold.bankChange.' + k]
    assert b[k].startswith(was) and 'v0.18.301' in b[k][len(was):] and 'whoMayShorten' in b[k][len(was):], k
w = b['whoMayShorten']
assert w.startswith('v0.18.301')
for t in ('Super admin', 'super_admin_only', '403 forbidden', 'PUT /admin/payments/bank-change-hold', '0 included',
          'POST /admin/drivers/{driverId}/bank-hold/release', 'nothing is saved', 'longer', 'settings.publish', 'Mark as paid', 'older admin page'):
    assert t in w, t
f = b['freshCode']
for t in ('totpCode', 'recoveryCode', 'adminTwoFactor.freshCode', 'totp_not_enrolled', 'invalid_totp_code', '429 rate_limited', 'sign_in_locked', 'missing or wrong'):
    assert t in f, t
a = b['audit']
for t in ('payout.bank_hold_setting', 'payout.bank_hold_release', 'reason', 'one row', 'never the code'):
    assert t in a, t
# Words only: the zone of a new ticket opened by an admin's message.
z, zwas = c['chat']['adminMessage']['route'], old['chat.adminMessage.route']
assert z.startswith(zwas) and 'the writing admin covers' in z[len(zwas):] and 'keeps its own zone' in z[len(zwas):]
# The same names as the bank payouts switch.
for t in ('super_admin_only', 'invalid_totp_code', 'totp_not_enrolled', 'sign_in_locked'):
    assert t in c['bankPayouts']['whoMayChange'] + c['bankPayouts']['freshCode'], t
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S, P = o['components']['schemas'], o['paths']
for n in ('AdminBankHoldRelease', 'AdminBankChangeHoldSettingCommand'):
    p = S[n]['properties']
    assert p['totpCode']['pattern'] == '^[0-9]{6}$' and 'recoveryCode' in p, n
    assert not {'totpCode', 'recoveryCode'} & set(S[n]['required']) and 'reason' in S[n]['required'], n
for path, m in (('/admin/drivers/{driverId}/bank-hold/release', 'post'), ('/admin/payments/bank-change-hold', 'put')):
    assert 'super_admin_only' in P[path][m]['description'] and '429' in P[path][m]['responses'], path
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.301 (BANK CHANGE PAUSE: SUPER ADMIN ONLY' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.301 bank change pause: shorter or ended early only by a Super admin with a fresh code, audited: ok')
