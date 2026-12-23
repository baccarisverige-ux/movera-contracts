#!/usr/bin/env python3
# v0.18.255 (WORDS ONLY, leading session 2026-12-23 08:53, the supervisor's point 2): all money of a member's time is the company's.
import json
c = json.load(open('contract.json'))
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 255)
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.255 (WORDS ONLY' in md + ch
cp = c['companyPay']
B = c['textsBefore0_18_255']
for p in ('companyPay.stamp', 'companyPay.companyPayout'):
    o = cp
    for part in p.split('.')[1:]:
        o = o[part]
    assert o.startswith(B[p]), 'Rule 21: ' + p
st = cp['stamp'][len(B['companyPay.stamp']):]
for w in ('ALL money', 'card rides', 'wallet part', 'card tip', 'pay rise', 'bonus', 'hand entry', 'cash in his hand', 'debt', 'before the joining', 'after the leaving', 'replaces'):
    assert w in st, w
cpo = cp['companyPayout'][len(B['companyPay.companyPayout']):]
assert 'carried to its next payouts' in cpo and "never taken from the driver's own" in cpo
print('v0.18.255 all money of a member is the company\'s: ok')
# H's read (session A 09:27): release 1 in two steps.
assert cp['releases'].startswith(B['companyPay.releases'])
assert "Release 1 ships in two steps (supervisor NO on #486): 1a = the stamp only, no split, payouts_weekly_once stays; 1b, later = the new index and the split." in cp['releases']
print('v0.18.255 release 1 in two steps: ok')
