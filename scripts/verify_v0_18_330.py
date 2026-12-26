#!/usr/bin/env python3
"""v0.18.330 (R13): a finish preview frozen before a later change of the ride, sent as previewId, is not used any more, on every
ride (409 conflict, reason price_changed, with a fresh preview). One sentence; no field, nothing removed. X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 330), c['version']
f = c['completePreview']
# The old wording is kept, and the new sentence follows it.
assert f['frozen'].startswith(f['frozenBefore0_18_330']) and f['frozenBefore0_18_330'].startswith(f['frozenBefore0_18_99'])
new = f['frozen'][len(f['frozenBefore0_18_330']):]
assert new.startswith(' v0.18.330 (R13')
for t in ('before a later change of the ride', 'route or stops', 'category', 'payment method', 'booked fare', 'surge', 'extras or quote',
          "an admin's change of the driver's pay, of the charged waiting or of the driver's bonus", 'any other change that prices the ride again',
          "the ride's running timers and the driver's position do not count", 'a preview stays the price while only they move',
          'sent as previewId', 'also one not paid in the car', '409 conflict, reason price_changed', 'with a fresh preview',
          'the trip is not completed', 'a complete without previewId is unchanged'):
    assert t in new, t
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert o['info']['version'] == c['version']
assert 'v0.18.330 (R13' in json.dumps(o['components']['schemas']['CompleteCommand'], ensure_ascii=False)
md = open('CONTRACT.md', encoding='utf-8').read()
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
for v, title in (('330', 'THE FINISH PREVIEW AFTER A CHANGE OF THE RIDE'), ('328', 'RELEASE 3: ONE NUMBER')):
    assert notes.count(f'v0.18.{v} ({title}') == 1, v
print('v0.18.330 the finish preview after a change of the ride: ok')
