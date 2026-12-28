#!/usr/bin/env python3
"""v0.18.300 (bank payouts switch, on 0.18.272): bankPayouts is a kept key of driver_app_config (left out = kept, never = off);
the code and the reason are asked once, at the publish; a draft save that changes the value is for a Super admin only; the
payout day is left out for a driver whose payout waits for the switch. The 0.18.271 and 0.18.272 texts stay. Technical only.
Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 300), c['version']
bp = c['bankPayouts']
KEYS = ('kept', 'draftSave', 'changeAtPublish', 'pendingDraft', 'copiedDocuments', 'payoutDay')
for k in KEYS:
    assert bp[k].startswith('v0.18.300'), k
kk = c['configDocs']['keptKeys']
assert 'bankPayouts' in kk['driver_app_config'] and 'v0.18.300' in kk['driverAppConfigNote']
assert c['configDefaults']['bankPayouts'] == {'on': False}
for t in ('left out = kept, never = off', 'every write path', 'PUT', 'publish', 'restore', 'use-standard', 'removeKeys', 'on false', 'a waiting change is undone'):
    assert t in bp['kept'], t
for t in ('Super admin', '403 forbidden, reason super_admin_only', 'no code', 'changes nothing live', 'stored value'):
    assert t in bp['draftSave'], t
for t in ('once, at the publish', 'a code works only once', 'live only at the publish', 'totpCode or recoveryCode', 'reason_required',
          'invalid_totp_code', 'totp_not_enrolled', 'sign_in_locked', 'nothing is published', 'payout.bank_payouts_switch'):
    assert t in bp['changeAtPublish'], t
for t in ('another admin', 'super_admin_only', 'admin page', 'publish', 'undo'):
    assert t in bp['pendingDraft'], t
for t in ('country standard', 'never carries bankPayouts', 'keeps its own live value'):
    assert t in bp['copiedDocuments'], t
for t in ('nextPayoutLocal', 'payoutDueLocal', 'left out, never null', 'active payout account', 'paid by hand', 'exactly as today'):
    assert t in bp['payoutDay'], t
for t in ('manual or automatic', 'active payout account', 'no longer refuses', 'paid_by_card_transfer', 'Never twice', 'exactly one pays'):
    assert t in bp['byHand'], t
for t in ('active payout accounts', 'pending payouts above 0', 'card flow', 'must be 0'):
    assert t in bp['releaseCheck'], t
# The owner's four answers of 25 December 2026.
for k, words in {
    'noZone': ('first zone', 'at the moment', 'waits', 'GET /admin/payouts', 'every zone'),
    'standardRefused': ('country standard', '409 conflict, reason bank_payouts_zone_only', 'draft', 'publish', 'restore', 'turned off'),
    'waitingSum': ('heldBalance', 'by its own zone', 'active payout account', 'the same planned amount', 'after what the driver owes', 'not in it', 'as before'),
    'notSentByHand': ('reason', '5-500', 'not_sent', 'reason_required', 'paid_by_card_transfer', 'card_job_running', 'at every such click', 'never closed blind', 'never sends it after', 'first asks Stripe'),
}.items():
    assert bp[k].startswith('v0.18.300'), k
    for t in words:
        assert t in bp[k], (k, t)
assert 'heldBalance unchanged' not in bp['driverView'] and 'bankPayouts.waitingSum' in bp['driverView']
assert 'bankPayouts.noZone' in bp['zoneSwitch'] and 'bankPayouts.notSentByHand' in bp['byHand']
# The 0.18.272 texts are kept and point at what replaces a part of them.
assert bp['whoMayChange'].startswith('v0.18.272 (') and 'v0.18.300' in bp['whoMayChange']
assert bp['freshCode'].startswith('v0.18.272: ') and 'v0.18.300' in bp['freshCode']
assert bp['audit'].startswith('v0.18.272: ') and 'v0.18.300' in bp['audit']
assert 'v0.18.300' in c['payouts']['schedule']['nextPayout']['rule'] and 'v0.18.300' in c['driverPayoutDetails']['payoutDueLocal']
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S, P = o['components']['schemas'], o['paths']
u = S['ConfigDraftUpdate']['properties']['removeKeys']
assert 'bankPayouts' in u['items']['enum'] and u['maxItems'] == len(u['items']['enum'])
for m, p in (('put', ''), ('post', '/publish'), ('post', '/restore'), ('post', '/use-standard')):
    assert 'v0.18.300 (contract.json#bankPayouts)' in P['/admin/config/{doc}' + p][m]['description'], p
assert 'v0.18.300' in S['DriverAppConfig']['properties']['bankPayouts']['description']
for n in ('nextPayoutAt', 'nextPayoutLocal', 'nextPayoutTimeZone'):
    assert n not in S['DriverPayoutPage'].get('required', []), n
assert 'v0.18.300' in P['/driver/payouts']['get']['description'] and 'v0.18.300' in P['/driver/payouts/week']['get']['description']
assert 'manual or automatic' in P['/admin/payouts/{payoutId}/paid']['post']['description'] and 'not_sent' in P['/admin/payouts/{payoutId}/paid']['post']['description']
assert 'the switch holds back' in S['DriverPayoutAccount']['properties']['heldBalance']['description']
for p in ('put', ''), ('post', '/publish'), ('post', '/restore'):
    assert 'bank_payouts_zone_only' in P['/admin/config/{doc}' + p[1]][p[0]]['description'], p
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
LINE = 'CHANGES 0.18.272: the code is asked once, at the publish, not also at the draft save; reason: a code works once and nothing is live before the publish.'
assert LINE in bp['changes272']
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.300 (BANK PAYOUTS SWITCH: KEPT, ONE CODE AT THE PUBLISH' in notes
assert LINE in next(x for x in notes.split('\n') if x.startswith('v0.18.300 (BANK'))
print('v0.18.300 bank payouts switch: kept key, one code at the publish, payout day left out: ok')
