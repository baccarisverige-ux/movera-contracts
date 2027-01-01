#!/usr/bin/env python3
"""v0.18.348 (job TEN OF TEN, owner 2027-01-01): GET /admin/config/{doc} also answers the published document beside the
draft (ConfigDraft.liveDocument). Optional and read only; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
y = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 348), c['version']
d = y['components']['schemas']['ConfigDraft']
live = d['properties']['liveDocument']
assert live['oneOf'] == d['properties']['document']['oneOf'], 'the same kinds of document as the draft'
assert 'liveDocument' not in d['required'], 'optional: an older server leaves it out'
assert 'GET answer only' in live['description'] and 'Absent when' in live['description']
for method in ('put', 'post'):  # never asked for in a request
    for path, item in y['paths'].items():
        if path.startswith('/admin/config/') and method in item:
            assert 'liveDocument' not in json.dumps(item[method].get('requestBody', {})), (method, path)
rule = c['configDocs']['liveDocument']
for words in ('v0.18.348', 'read-only', 'same right and the same masking', 'PUT, publish and use-standard do not carry it', 'a saved draft is not live'):
    assert words in rule, words
assert 'v0.18.348' in y['paths']['/admin/config/{doc}']['get']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.348 (' in md and 'ConfigDraft.liveDocument' in md
print('v0.18.348 ok')
