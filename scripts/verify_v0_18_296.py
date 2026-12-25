#!/usr/bin/env python3
"""v0.18.296 (W1-20, the owner's order of 2026-12-25): the zone content item legal can no longer ask people to accept again
(reaccept is retired there); terms are accepted per country (contract.json#legal.accept). Words and one new reason value; the
field stays in the body and in the answer, nothing is removed or renamed. X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 296), c['version']
ct = c['content']
# The texts of v0.10.0 stay as they were.
assert ct['legal'].startswith('When a legal item is published with reaccept true:') and 'reaccept? (legal only)' in ct['item']
r = ct['reacceptRetired']
assert r.startswith('v0.18.296')
for t in ('retired', '400 invalid_request, reason reaccept_retired', 'nothing is published', 'reaccept false', 'rollback', 'legal.accept', 'already stored'):
    assert t in r, t
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = o['components']['schemas']
P = S['ContentPublishCommand']
assert P['properties']['reaccept']['type'] == 'boolean' and 'reaccept_retired' in P['properties']['reaccept']['description']
assert 'reaccept' not in P['required']
assert S['ContentItem']['properties']['reaccept']['type'] == 'boolean'
assert 'reaccept' in S['LegalPublishCommand']['properties'] and 'reaccept_retired' not in json.dumps(S['LegalPublishCommand'])
for p in ('publish', 'rollback'):
    assert 'reaccept_retired' in o['paths']['/admin/content/{slot}/' + p]['post']['description'], p
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.296 (ZONE TERMS SWITCH RETIRED' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.296 zone terms switch retired: ok')
