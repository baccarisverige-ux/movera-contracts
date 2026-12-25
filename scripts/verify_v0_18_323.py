# v0.18.323: in the support chat an AI answers first, a person after; off until a Super admin switches it on.
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
o = yaml.load(open('openapi.yaml', encoding='utf-8'), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader))
A, S, P = c['supportDesk']['aiFirst'], o['components']['schemas'], o['paths']
T = S['SupportTicket']['properties']
assert T['aiState']['enum'] == ['thinking', 'talking', 'asked', 'handed', 'solved']
assert T['handedReason']['enum'] == A['handedReasons'] and 'handedAt' in T
assert not {'aiState', 'handedAt', 'handedReason'} & set(S['SupportTicket'].get('required', []))
for name in ('question', 'yes', 'no', 'handOverAfterNoOrAsked', 'handOverElse', 'wantPerson', 'emergency'):
    assert set(A['words'][name]) == {'en', 'sv', 'fr'}, name
assert A['words']['name'] == 'Movera AI assistant'
assert P['/support/tickets/{ticketId}/solved']['post']['x-actor'] == ['rider', 'driver']
for path, method in (('', 'get'), ('', 'put'), ('/testers', 'post'), ('/testers/remove', 'post')):
    call = P['/admin/support/ai' + path][method]
    assert call['x-actor'] == ['admin'] and call['x-permission'] == 'settings.edit', path
assert 'aiFirst' not in S['SupportSettings']['properties'], 'apart from the settings an older admin page saves'
assert all('key' not in p.lower() for p in S['SupportAiSettings']['properties']), 'the key is never shown'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.323 (THE AI ANSWERS FIRST' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.323 the AI answers first in the support chat: ok')
