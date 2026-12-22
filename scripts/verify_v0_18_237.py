#!/usr/bin/env python3
# v0.18.237 (plan job 33, owner 2026-12-22): "Verify your identity" (contract.json#driverOnboarding.identityCheck), off per country.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 237), 'version 0.18.237 or later'
O = c['driverOnboarding']
I = O['identityCheck']
D = I['defaults']
assert I['since'] == '0.18.237' and D == {'enabled': False, 'maxFailures': 3, 'challengeSeconds': 60, 'frames': {'min': 4, 'max': 6, 'maxBytes': 204800}, 'attestationMaxBytes': 16384, 'maxStartsPerDay': 10}
assert I['results'] == ['ready', 'retry', 'sent_to_support'] and 'NOT approved' in I['resultRule'] and 'passed' not in json.dumps(I)
assert O['documents']['types']['info_session']['kind'] == 'admin_check' and 'only a person approves it' in I['approval']
assert len(I['errors']) == 12 and all(k.startswith('identity_') for k in I['errors'])
assert 'No frame is kept' in I['privacy'] and 'reviewFrame' not in json.dumps(I) and 'frameUrl' not in json.dumps(I), 'one frame for staff waits for the lawyer'
L = I['line']
assert len(L['order']) == 5 and 'older than `since`' in L['order'][2] and 'without the header it counts as older' in L['gate']
assert 'info_session_needed' in O['reminders']['kinds'] and 'info_session' in O['reminders']['fixTargets']
A = c['appPaymentMethods']['redirect']
for w in ('returnURL movera-rider://stripe-redirect', 'movera-rider://safepay', "the payment's status is always read from Stripe", "Android uses Stripe's own address"):
    assert w in A, w
Y = yaml.safe_load(open('openapi.yaml'))
S, P = Y['components']['schemas'], Y['paths']
assert 'info_session_needed' in S['DriverReminder']['properties']['kind']['enum']
perm = lambda p, m: P[p][m].get('x-permission')
assert perm('/admin/identity/settings', 'get') == 'settings.read' and perm('/admin/identity/settings/{country}', 'put') == 'settings.publish' and perm('/admin/identity/reviews', 'get') == 'documents.approve'
assert P['/driver/identity/sessions']['post']['x-actor'] == ['driver'] and 'multipart/form-data' in P['/driver/identity/sessions/{sessionId}/finish']['post']['requestBody']['content']
assert S['IdentitySessionStarted']['properties']['steps']['minItems'] == 4 and 'attestation' not in S['IdentityFinishUpload']['required']
md, ch = open('CONTRACT.md', encoding='utf-8').read(), open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.237 (IDENTITY CHECK' in md + ch
_k = '\nv0.18.230 (B4 WALLET RECEIPT CARD'
assert _k in ch and _k not in md and 'note moved in v0.18.237' in md
print('v0.18.237 identity check: ok')
