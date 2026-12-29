# v0.18.323: in the support chat an AI answers first, a person after; off until a Super admin switches it on.
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
o = yaml.load(open('openapi.yaml', encoding='utf-8'), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader))
A, S, P = c['supportDesk']['aiFirst'], o['components']['schemas'], o['paths']
T = S['SupportTicket']['properties']
assert T['aiState']['enum'] == ['thinking', 'talking', 'asked', 'offered', 'handed', 'solved']
assert T['handedReason']['enum'] == A['handedReasons'] and 'handedAt' in T
assert not {'aiState', 'handedAt', 'handedReason'} & set(S['SupportTicket'].get('required', []))
for name in ('question', 'yes', 'no', 'handOverAfterNoOrAsked', 'handOverElse', 'wantPerson', 'emergency'):
    assert set(A['words'][name]) == {'en', 'sv', 'fr'}, name
# v0.18.345: the name became Orbit (owner 2026-12-29); this check now holds the kept old name.
assert A['words'].get('nameBefore0_18_345', 'Movera AI assistant').endswith('Movera AI assistant') and A['words']['name'] in ('Movera AI assistant', 'Orbit')
assert P['/support/tickets/{ticketId}/solved']['post']['x-actor'] == ['rider', 'driver']
assert [list(x['properties']) for x in S['TicketSolvedAnswer']['oneOf']] == [['solved'], ['person']], 'each answer names its question'
assert 'only a staff member ends it' in A['danger'] and 'system_health:support_ai' in A['down']
assert S['TicketMessage']['properties']['auto']['enum'][-3:] == ['ai', 'ai_handed', 'emergency']
H = S['SupportTopics']
assert list(H['properties']['supportAi']['properties']) == ['answersFirst', 'name'] and 'supportAi' not in H['required'] and 'absent in every other case' in A['beforeWriting']
for path, method in (('', 'get'), ('', 'put'), ('/testers', 'post'), ('/testers/remove', 'post')):
    call = P['/admin/support/ai' + path][method]
    assert call['x-actor'] == ['admin'] and call['x-permission'] == 'settings.edit', path
assert 'aiFirst' not in S['SupportSettings']['properties'], 'apart from the settings an older admin page saves'
assert all('key' not in p.lower() for p in S['SupportAiSettings']['properties']), 'the key is never shown'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.323 (THE AI ANSWERS FIRST' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.323 the AI answers first in the support chat: ok')
