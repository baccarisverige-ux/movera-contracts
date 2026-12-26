#!/usr/bin/env python3
"""v0.18.331: driverShareTakenBack of a reversed no-show is true only when money was really taken back from the driver. One
sentence; no field, nothing removed. X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 331), c['version']
r = c['arrivedWaiting']['reverseNoShow']
# The old wording is kept, and the new sentence follows it.
assert r['effect'].startswith(r['effectBefore0_18_331'])
new = r['effect'][len(r['effectBefore0_18_331']):]
assert new.startswith(' v0.18.331 (')
for t in ('driverShareTakenBack is true only when money was really taken back from the driver', 'paid for this no-show',
          'false when he was paid nothing', 'also with takeBackDriverShare true', 'no earnings adjustment'):
    assert t in new, t
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert o['info']['version'] == c['version']
rev = o['components']['schemas']['Cancellation']['properties']['reversal']
assert 'v0.18.331 (' in rev['description'] and rev['properties']['driverShareTakenBack']['type'] == 'boolean'
md = open('CONTRACT.md', encoding='utf-8').read()
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
for v, title in (('331', 'A REVERSED NO-SHOW SAYS'), ('330', 'THE FINISH PREVIEW AFTER A CHANGE OF THE RIDE')):
    assert notes.count(f'v0.18.{v} ({title}') == 1, v
print('v0.18.331 a reversed no-show says what was really taken back: ok')
