#!/usr/bin/env python3
# v0.18.260 (WORDS AND SMALL FIELDS, leading session 2026-12-23 16:57): L-MOVERA-MSG-EMOJI, L-BOOKED-LINE, PayoutLine cleaning_fee (Q77).
import json, yaml
c = json.load(open('contract.json'))
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
api = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = api['components']['schemas']
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 260)
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.260 (' in md + ch
B = c['textsBefore0_18_260']
def appended(path, *words):
    cur = c
    for k in path.split('.'):
        cur = cur[k]
    assert cur.startswith(B[path]), 'Rule 21 ' + path
    new = cur[len(B[path]):]
    for w in words:
        assert w in new, (path, w)
appended('driverNoticeGroups.moveraSend.single', 'L-MOVERA-MSG-EMOJI', '300 characters as people see them', "299", 'never inside an emoji', 'whole text stays')
appended('auth.devices.sending.note', 'L-MOVERA-MSG-EMOJI', "the notice's body as stored")
appended('pickupWaiting.pickupMove.note', 'L-BOOKED-LINE', 'TripProjection.routePolyline', 'before the move is saved', 'half', 'quarter', 'never stops the move')
assert c['payouts']['lines'][-2:] == ['movera_credit', 'cleaning_fee']
assert S['PayoutLine']['properties']['code']['enum'][-1] == 'cleaning_fee'
appended('cleaningClaims.questions.payoutLine', 'Q77', 'answered')
appended('cleaningClaims.money', 'PayoutLine cleaning_fee')
print('v0.18.260 words and the cleaning_fee payout line: ok')
