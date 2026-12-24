#!/usr/bin/env python3
"""v0.18.269 (L's two points on 0.18.267 35ea5542, via session A 12:29): (1) the running clock behind GeoFix.ageAtSendMs keeps
counting while the phone sleeps; (2) a phone that gives no width: accuracy 0 is sent and the server counts 0 as unknown (wide),
never as a precise fix. Words only on contract.json#sendAge; the 0.18.267 texts stay; X-Api-Version 0.5."""
import json, subprocess
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 269), c['version']
sa = c['sendAge']
old = json.loads(subprocess.check_output(['git', 'show', '35ea5542:contract.json']))['sendAge']
for k, v in old.items():
    assert sa[k] == v, 'the 0.18.267 text stays: ' + k
sl = sa['clockInSleep']
assert sl.startswith('v0.18.269') and 'NEXT version' not in sl
for w in ('keeps counting while the phone sleeps', 'not a stopwatch that stands still', 'ageAtSendMs'):
    assert w in sl, w
nw = sa['noWidth']
assert nw.startswith('v0.18.269')
for w in ('accuracy 0', 'unknown', 'wide', 'never as', '50 m'):
    assert w in nw, w
y = open('openapi.yaml', encoding='utf-8').read()
assert 'v0.18.269 (contract.json#sendAge' in y
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
print('v0.18.269 age at sending: clock in sleep, no width: ok')
