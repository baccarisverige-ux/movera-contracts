# v0.18.345 (working number; Orbit repair 2026-12-29): the AI that answers first is called Orbit (owner 2026-12-29,
# choice a), one word, the same in every language; the old name is kept (Rule 21). The route a blocked rider with a
# limited session may still call to answer "Is your problem solved?" is in the contract's list, so no server names it by hand.
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
o = yaml.load(open('openapi.yaml', encoding='utf-8'), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader))
A = c['supportDesk']['aiFirst']
assert A['words']['name'] == 'Orbit', 'the AI is called Orbit'
assert A['words']['nameBefore0_18_345'].endswith('Movera AI assistant'), 'the old name is kept'
assert 'is Orbit' in A['messages'] and 'Movera AI assistant' not in A['messages'].split('before v0.18.345')[0]
assert 'Orbit' in o['components']['schemas']['SupportTopics']['properties']['supportAi']['properties']['name']['description']
assert 'POST /support/tickets/{ticketId}/solved' in c['riderModeration']['limitedSession']['open']
print('v0.18.345 the AI is called Orbit; the solved route stands in the limited session list: ok')
