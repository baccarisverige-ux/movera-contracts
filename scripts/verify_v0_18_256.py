#!/usr/bin/env python3
# v0.18.256 (WORDS ONLY, leading session 2026-12-23 11:06): after an Accept, maxPrice never goes above agreedPrice + maxRaisePercent.
import json
c = json.load(open('contract.json'))
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 256)
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.256 (WORDS ONLY' in md + ch
B = c['textsBefore0_18_256']
rc = c['longRide']['price']['routeChange']
assert rc.startswith(B['longRide.price.routeChange']), 'Rule 21'
assert 'never above agreedPrice + maxRaisePercent' in rc[len(B['longRide.price.routeChange']):] and 'after the change' in rc
print('v0.18.256 maxPrice capped after a route change: ok')
