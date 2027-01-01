#!/usr/bin/env python3
"""v0.18.358 (job TEN OF TEN, owner 2027-01-01): the terms publish may say which version it was made from and is refused
when that is no longer the newest. Optional; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
y = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 358), c['version']
d = y['components']['schemas']['LegalPublishCommand']
field = d['properties']['expectedVersion']
assert field['type'] == 'integer' and field['minimum'] == 0, '0 = the built-in drafts'
assert d['required'] == ['terms', 'privacy'], 'optional: an older admin page leaves it out'
rule = c['legal']['publishExpected']
for words in ('v0.18.358', 'optional expectedVersion', '409 version_mismatch', 'nothing is published and nothing is audited', 'Without expectedVersion the publish works as before', 'never merges'):
    assert words in rule, words
assert 'version_mismatch' in json.dumps(c['errors']), 'an existing code'
post = y['paths']['/admin/legal/{country}/publish']['post']
assert 'v0.18.358' in post['description'] and '409' in post['responses']
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.358 (' in md and 'contract.json#legal.publishExpected' in md
print('v0.18.358 ok')
