#!/usr/bin/env python3
"""v0.18.305: a line in the support chat says which staff member joined (TicketMessage.auto support_joined); not a setting.
Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 305), c['version']
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = o['components']['schemas']
sd = c['supportDesk']
j = sd['joinedLine']
assert j['since'] == '0.18.305' and j['rule'].startswith('v0.18.305') and 'not a setting' in j['rule']
assert j['text'] == {'en': '{name} has joined the conversation', 'sv': '{name} har gått med i konversationen', 'fr': '{name} a rejoint la conversation'}
assert j['noName'] == 'Movera Support'
for k, words in {'message': ('from: support', 'auto: support_joined', 'whole sentence', 'supportName', 'Never a last name'),
                 'when': ('claim', 'takes it over', 'answers', 'three lines', 'no new line', 'Opening to read'),
                 'notAnAnswer': ('firstReplyAt', 'waitingSince', 'unreadForAdmin', 'lastMessageAt', 'SupportTicket.unread', 'SupportTicket.lastMessage', 'no push'),
                 'apps': ('older app', 'ordinary support message'), 'order': ('before the greeting',)}.items():
    assert all(w in j[k] for w in words), k
assert 'support_joined' not in sd['autoMessages']['when'] and 'support_joined' not in [m['id'] for m in sd['autoMessages']['defaults']]
assert 'support_joined' in S['TicketMessage']['properties']['auto']['enum']
assert 'support_joined' not in S['SupportAutoMessage']['properties']['when']['enum'], 'an admin cannot edit it'
assert S['TicketMessage']['properties']['from']['enum'] == ['rider', 'driver', 'support']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.305 (ANNA HAS JOINED THE CONVERSATION' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.305 the line that a staff member joined the conversation: ok')
