#!/usr/bin/env python3
# v0.18.252: one additive step (JOBS-2026-12-23, session D): callsOn (L-CALLS-HIDDEN), the photo list
# (L-PHOTOS-LIST-SERVER), the refused payment change (L-SWITCH-DECLINED-WORDS), test phones (L-TEST-PHONES-SHARED).
import json, re
c = json.load(open('contract.json'))
o = json.load(open('contract.json'))
api = open('openapi.yaml', encoding='utf-8').read()
md = open('CONTRACT.md', encoding='utf-8').read()
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 252), 'version 0.18.252 or later'
assert '\nv0.18.252 (' in md
# L-CALLS-HIDDEN
co = c['inAppCalls']['callsOn']
assert 'TripProjection.callsOn' in co and 'calls_off' in co and 'POST /offers/{offerId}/accept' in co and 'Absent' in co
assert re.search(r'\n        callsOn:\n          type: boolean', api), 'TripProjection.callsOn in openapi'
print('v0.18.252 callsOn: ok')
