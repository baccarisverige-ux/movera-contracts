#!/usr/bin/env python3
"""v0.18.332: batch 1 of release list 2, one number for two texts (v0.18.324, v0.18.297) on v0.18.331. A join, no new text of
its own; one new reason value, nothing removed. X-Api-Version 0.5."""
import json, os, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 332), c['version']
md = open('CONTRACT.md', encoding='utf-8').read()
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
for v, title in (('332', 'BATCH 1 OF RELEASE LIST 2'), ('331', 'A REVERSED NO-SHOW SAYS'), ('330', 'THE FINISH PREVIEW AFTER A CHANGE OF THE RIDE'), ('328', 'RELEASE 3: ONE NUMBER'),
                 ('324', "RIDER'S NOTIFICATION LIST"), ('297', 'APPROVE ONLY AFTER OPENING')):
    assert notes.count(f'v0.18.{v} ({title}') == 1, v
# The two texts, the ones they follow, and their own checks are all here.
assert 'v0.18.324' in c['riderTripPush']['note']
assert c['driverOnboarding']['documents']['approveAfterOpening'].startswith('v0.18.297')
assert 'v0.18.330 (R13' in c['completePreview']['frozen']
assert ' v0.18.331 (' in c['arrivedWaiting']['reverseNoShow']['effect']
for v in ('297', '324', '330', '331'):
    assert os.path.exists(f'scripts/verify_v0_18_{v}.py'), v
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert o['info']['version'] == c['version']
assert 'not_opened' in o['paths']['/admin/documents/{documentId}/review']['post']['description']
print('v0.18.332 batch 1 of release list 2, two texts under one number: ok')
