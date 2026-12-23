#!/usr/bin/env python3
# v0.18.251: TripFinish.positionOld (admin view only) and the refusal card_refund_sent.
import json
import yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 251), 'version 0.18.251 or later'
po = c['finish']['earlyEnd']['positionOld']
assert 'TripFinish.positionOld { ageSeconds, distanceMeters }' in po and 'admin view' in po and '120 seconds' in po
assert '2 km for each minute of its age' in po and 'SERVER received it' in po and 'present only in the first case' in po  # K: the real rule (#469)
assert 'counts as no position, so the trip is not ended early' not in po  # the refused always-rule
sa = c['cardPayments']['cardRefundFailedAdmin']['sentAfterAll']
assert '409 conflict, reason card_refund_sent' in sa
assert 'wait, and look again later' in sa and '400 kr given back for 200 kr' in sa  # K's two wording notes
assert '/let-rider-choose' in sa and '/admin/refunds/{refundId}/paid' in sa
assert 'GET /admin/refunds/card-failed' in c['cardPayments']['cardRefundFailedAdmin']['list']  # already since 0.18.247
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
p = o['components']['schemas']['TripFinish']['properties']['positionOld']
assert set(p['required']) == {'ageSeconds', 'distanceMeters'}
assert p['properties']['ageSeconds']['type'] == 'integer' and p['properties']['distanceMeters']['type'] == 'integer'  # L: never decimals
assert 'positionOld' not in o['components']['schemas']['TripFinish'].get('required', [])  # optional
for path in ('/admin/refunds/card-failed/{failureId}/let-rider-choose', '/admin/refunds/{refundId}/paid'):
    assert 'card_refund_sent' in o['paths'][path]['post']['description'], path
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.251 (OLD POSITION AT AN EARLY END' in md + ch
assert '\nv0.18.244 (LAST TEXTS' in md + ch
print('v0.18.251 old position at an early end: ok')
# leading session 23:39: the alert desk take text (Rule 21: the old text stays at the start, kept in textsBefore0_18_251)
for p, old in c['textsBefore0_18_251'].items():
    if p == 'note':
        continue
    o = c
    for k in p.split('.'):
        o = o[k]
    assert isinstance(o, str) and o.startswith(old) and o != old, p
tk = c['alertDesk']['commands']['take']
assert 'neither found nor recorded' in tk and 'permission_missing' in tk and 'only for an alert the server has found' in tk
assert 'neither found nor' in open('openapi.yaml').read()  # the take path's description is made from the contract text
assert '(3) alertDesk.commands.take' in md
print('v0.18.251 alert desk take: ok')
