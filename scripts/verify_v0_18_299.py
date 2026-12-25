#!/usr/bin/env python3
"""v0.18.299: the staff ticket list (GET /admin/tickets) carries each ticket's newest message as SupportTicket.lastMessage,
and a reopened ticket tells its owner once. The v0.18.268 line of the person's list keeps its text. X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 299), c['version']
sd = c['supportDesk']
s, r = sd['staffLastWords'], sd['reopenNotice']
assert s['since'] == r['since'] == '0.18.299'
for w in ('GET /admin/tickets', 'SupportTicket.lastMessage', 'messageId, from, text, at', 'auto', 'adminName', 'no lastMessage', 'not cut'):
    assert w in s['rule'], w
assert 'never' in s['notesNever']
for w in ('/reopen', 'support_reply', 'movera_message', 'data { ticketId, texts }', 'No new notice kind'):
    assert w in r['rule'], w
assert set(r['body']) == {'en', 'sv', 'fr'} and all(r['body'].values())
assert 'reason' in r['never'] and 'cannot see' in r['never']
assert sd['lastWords']['since'] == '0.18.268' and sd['lastWords']['notAdmin'] == 'Person views only: GET /admin/tickets is not changed by this line.'
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
t = o['components']['schemas']['SupportTicket']
assert t['properties']['lastMessage']['allOf'][0]['$ref'] == '#/components/schemas/TicketMessage'
assert 'lastMessage' not in t.get('required', []) and 'v0.18.299' in t['properties']['lastMessage']['description']
assert 'v0.18.299' in o['paths']['/admin/tickets']['get']['description']
assert 'v0.18.299' in o['paths']['/admin/tickets/{ticketId}/reopen']['post']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.299 (STAFF TICKET LIST LAST WORDS' in notes
print('v0.18.299 staff ticket list last words and the reopen notice: ok')
