#!/usr/bin/env python3
"""v0.18.297 (A 2, the owner's order of 2026-12-25): staff approve a paper that has a file only after THIS admin opened the
file's current version (409 conflict, reason not_opened). One new reason value; no field, nothing removed or renamed.
X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 297), c['version']
d = c['driverOnboarding']['documents']
assert 'reason no_file' in d['reviewNeedsFile']
a = d['approveAfterOpening']
assert a.startswith('v0.18.297')
for t in ('GET /admin/documents/{documentId}/file', '409 conflict, reason not_opened', '409 version_mismatch', 'nothing is approved',
          'POST /admin/documents/{documentId}/review', 'POST /admin/drivers/{driverId}/bank/review', 'renewal', 'another admin',
          'Reject', 'no file', 'reviewNeedsFile'):
    assert t in a, t
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
for p in ('/admin/documents/{documentId}/review', '/admin/drivers/{driverId}/bank/review'):
    op = o['paths'][p]['post']
    assert 'reason not_opened' in op['description'], p
    assert '409' in op['responses'], p
assert 'version' not in o['components']['schemas']['DocumentReviewCommand'].get('required', [])
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.297 (APPROVE ONLY AFTER OPENING' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.297 approve only after opening: ok')
