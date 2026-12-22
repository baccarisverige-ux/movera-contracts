#!/usr/bin/env python3
# v0.18.248: words only (route change half line, invoice receipt_not_ready, discount lines, Retry-After).
import json
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 248), 'version 0.18.248 or later'
for p, old in c['textsBefore0_18_248'].items():
    if p == 'note':
        continue
    o = c
    for k in p.split('.'):
        o = o[k]
    assert isinstance(o, str) and o.startswith(old) and o != old, p  # additive: the old text stays at the start
assert 'an earlier half line is not part of the current fare' in c['onTrip']['routeChange']['price']
assert '(the adjustment line that holds the half)' in c['onTrip']['routeChange']['price']  # K: the server's half line code is adjustment
assert 'minimum_adjust that holds the half' not in c['onTrip']['routeChange']['price']
assert 'receipt_not_ready' in c['sellerDetails']['invoice']['routes'] and 'receipt_not_ready' in c['sellerDetails']['invoice']['pdf']['routes']
e = c['promotions']['engine']
assert 'waiting' not in e['discountableLines'] and 'stop_waiting' not in e['discountableLines']
assert {'waiting', 'stop_waiting'} <= set(e['discountableLinesBefore0_18_248'])
assert set(e['discountableLines']) == set(e['discountableLinesBefore0_18_248']) - {'waiting', 'stop_waiting'}
assert 'Retry-After header' in c['driverOnboarding']['fleetInvitations']['dailyLimit']['rule']
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.248 (WORDS ONLY' in md + ch
assert '\nv0.18.241 (COMING BACK TO A DRIVER' in md + ch
print('v0.18.248 words only: ok')
