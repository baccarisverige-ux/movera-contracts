#!/usr/bin/env python3
"""v0.18.371 (job TEN OF TEN): settle a request key (contract.json#settleRequestKey). Additive; X-Api-Version 0.5."""
import json
import yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 371), c['version']
K = c['settleRequestKey']
assert K['outcomes'] == ['ran', 'never_ran', 'let_go', 'too_old']
for part, words in (('who', ('own keys only', 'no permission id')), ('neverRan', ('409 conflict, reason idempotency_key_reused', 'never will')), ('body', ('sentAgoMs', 'Never a clock time')), ('tooOld', ('24 hours', '23 hours', 'the key is not taken')),
                    ('waits', ('still running',)), ('repeat', ('No Idempotency-Key of its own', 'never has a second effect')), ('audit', ('admin.request_key.settled', 'never the stored answer'))):
    for w in words:
        assert w in K[part], (part, w)
spec = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
item = spec['paths']['/admin/request-keys/settle']
assert list(item) == ['post']
o = item['post']
assert o['x-actor'] == ['admin'] and 'x-permission' not in o and 'x-read-only' not in o
assert not any(p.get('$ref', '').endswith('/IdempotencyKey') for p in o['parameters']) and '409' not in o['responses']
S = spec['components']['schemas']
assert S['SettleRequestKeyRequest']['required'] == ['key'] and set(S['SettleRequestKeyRequest']['properties']) == {'key', 'sentAgoMs'}
R = S['SettledRequestKey']
assert R['required'] == ['outcome'] and set(R['properties']) == {'outcome', 'status', 'answer'} and R['properties']['outcome']['enum'] == K['outcomes']
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.371 (SETTLE A REQUEST KEY' in md and md.count('POST /admin/request-keys/settle') == 2
print('v0.18.371 ok')
