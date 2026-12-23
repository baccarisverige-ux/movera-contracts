#!/usr/bin/env python3
# v0.18.253: the voucher tries limit (question 26, leading 03:35) and L's plain sentence on cardHold.amount.
import json, yaml
c = json.load(open('contract.json'))
md = open('CONTRACT.md', encoding='utf-8').read()
api = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 253), 'version 0.18.253 or later'
assert '\nv0.18.253 (' in md
tl = c['promotions']['vouchers']['triesLimit']
assert tl['wrongCodes'] == 5 and tl['windowMinutes'] == 15 and tl['stopMinutes'] == 15 and tl['reason'] == 'voucher_tries_limit'
assert 'Retry-After' in tl['rule'] and 'not counted' in tl['rule'] and '429' in tl['rule']
r = api['paths']['/rider/vouchers/redeem']['post']['responses']['429']
assert 'voucher_tries_limit' in r.get('description', ''), '429 names the reason'
assert 'cardHold.amount' in md and 'changes meaning' in md and 'the main hold' in md and 'the sum of everything held' in md
print('v0.18.253 voucher tries limit and cardHold sentence: ok')
assert 'Retry-After' in r['headers']
# L-CALL-PUSH-LATE: the two push times cannot show a late push; the server's answer decides.
w = c['inAppCalls']['push']['when']
assert 'L-CALL-PUSH-LATE' in w and 'cannot show' in w and 'call_not_live' in w and 'Call failed' in w
assert 'L-CALL-PUSH-LATE' in md and 'call_not_live' in md
assert 'inAppCalls.push.when' in json.dumps(c['textsBefore0_18_253'])
print('v0.18.253 late call push: ok')
def at(path):
    o = c
    for part in path.split('.'):
        o = o[part]
    return o
for p, old in c['textsBefore0_18_253'].items():
    if p != 'note':
        assert at(p).startswith(old), 'Rule 21: ' + p
