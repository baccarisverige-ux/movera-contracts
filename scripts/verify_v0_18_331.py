#!/usr/bin/env python3
"""v0.18.331: batch 1 of release list 2, one number for three texts (v0.18.324, v0.18.297, v0.18.296) on v0.18.328. A join, with
one new sentence of its own (R13, completePreview.frozen); two new reason values, nothing removed. X-Api-Version 0.5."""
import json, os, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 331), c['version']
md = open('CONTRACT.md', encoding='utf-8').read()
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
for v, title in (('331', "BATCH 1 OF RELEASE LIST 2"), ('328', 'RELEASE 3: ONE NUMBER'), ('324', "RIDER'S NOTIFICATION LIST"),
                 ('297', 'APPROVE ONLY AFTER OPENING'), ('296', 'ZONE TERMS SWITCH RETIRED')):
    assert notes.count(f'v0.18.{v} ({title}') == 1, v
# The three texts and their own checks are all here.
assert 'v0.18.324' in c['riderTripPush']['note']
assert c['driverOnboarding']['documents']['approveAfterOpening'].startswith('v0.18.297')
assert c['content']['reacceptRetired'].startswith('v0.18.296')
# R13: a preview frozen before a later change of the ride is not used any more, on every ride; the old wording is kept.
f = c['completePreview']
assert f['frozen'].startswith(f['frozenBefore0_18_331']) and f['frozenBefore0_18_331'].startswith(f['frozenBefore0_18_99'])
r13 = f['frozen'][len(f['frozenBefore0_18_331']):]
for t in ('v0.18.331 (R13', 'before a later change of the ride', 'payment method', 'also one not paid in the car', '409 conflict, reason price_changed',
          'with a fresh preview', 'the trip is not completed',
          'sent as previewId', 'a complete without previewId is unchanged'):
    assert t in r13, t
for v in ('296', '297', '324'):
    assert os.path.exists(f'scripts/verify_v0_18_{v}.py'), v
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert o['info']['version'] == c['version']
assert 'not_opened' in o['paths']['/admin/documents/{documentId}/review']['post']['description']
assert 'reaccept_retired' in o['paths']['/admin/content/{slot}/publish']['post']['description']
print('v0.18.331 batch 1 of release list 2, three texts under one number: ok')
