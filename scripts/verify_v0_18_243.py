#!/usr/bin/env python3
# v0.18.243 (text only, Fable 1): old sentences corrected; every old text kept (contract.json#textsBefore0_18_243, CHANGELOG.md).
import json
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 243), 'version 0.18.243 or later'
B = c['textsBefore0_18_243']
assert len(B) == 25, 'note and 24 places'
assert "ends the other phones" not in json.dumps({k: v for k, v in c.items() if k != 'textsBefore0_18_243'}) and "ends the other phones' sessions" not in open('CONTRACT.md', encoding='utf-8').read()
A = "Since 0.18.233 the long stop is also not asked while the car is within 300 m of a stop it has not left, whether or not the driver is marked away from it (onTrip.rideCheck.detection.long_stop). Farther than 300 m, the rule above decides."
assert A in c['autoArrive']['stops']['apps']['server'] and A in open('CONTRACT.md', encoding='utf-8').read()
AL = "alarm: for a ride_check case opened by no answer, the zone's noAnswerAlarm at that moment; a case that was already open keeps its own alarm. A case with need_help always rings."
assert AL in open('CONTRACT.md', encoding='utf-8').read() and AL in open('tools/gen_openapi.py', encoding='utf-8').read()
assert 'After a server start, a question whose time ran out while the server was away waits 60 seconds more, once, before no answer counts.' in c['onTrip']['rideCheck']['ask']['noAnswer']
assert c['driverOnboarding']['reminders']['kinds']['account_not_active'].endswith('nor while info_session_needed or info_session_checking is sent.') and 'never while a scan waits for a person' in c['textsBefore0_18_245']['driverOnboarding.signUpReminders.note']
for p, old in B.items():
    if p == 'note':
        continue
    o = c
    for k in p.split('.'):
        o = o[k]
    assert type(o) is type(old) and o != old, p
flat = json.dumps({k: v for k, v in c.items() if k != 'textsBefore0_18_243'}, ensure_ascii=False)
for w in ('search ends (8 min)', 'Road routing (OSRM)', 'A no-answer ride_check incident is never escalated.', 'use the straight line where they had OSRM', '(not in this contract)."]'):
    assert w not in flat and w in json.dumps(B, ensure_ascii=False), w
md, ch = open('CONTRACT.md', encoding='utf-8').read(), open('CHANGELOG.md', encoding='utf-8').read()
for w in ('The server starts no check itself.', 'solving ends the claim, so any support admin of the country can reopen.'):
    assert w not in md and w in ch, w
assert 'Current version: **0.18.204**' not in open('README.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.243 (OLD SENTENCES' in md + ch
_k = '\nv0.18.236 (LONG RIDE'
assert _k in ch and _k not in md and 'note moved in v0.18.243' in md
print('v0.18.243 old sentences: ok')
