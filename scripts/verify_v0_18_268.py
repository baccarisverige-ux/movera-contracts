#!/usr/bin/env python3
"""v0.18.268 (support chat report SC-3, plan/reports/support-chat/REPORT.md; session A 12:07): the person's ticket list
(GET /support/tickets) carries each ticket's newest message (text, who wrote it, when) as SupportTicket.lastMessage, so the
apps can show the last words without opening every chat; reading the list marks nothing read. X-Api-Version stays 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 268), c['version']
lw = c['supportDesk']['lastWords']
assert lw['since'] == '0.18.268' and lw['rule'].startswith('v0.18.268') and 'NEXT version' not in lw['rule']
for w in ('SupportTicket.lastMessage', 'GET /support/tickets', 'newest', 'TicketMessage', 'auto', 'supportName'):
    assert w in lw['rule'], w
for w in ('marks nothing read', 'unread', 'notices'):
    assert w in lw['readsNothing'], w
assert 'without lastMessage' in lw['oldApps'] or 'ignore' in lw['oldApps']
assert 'admin' in lw['notAdmin']
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
p = o['components']['schemas']['SupportTicket']['properties']
assert p['lastMessage']['allOf'][0]['$ref'] == '#/components/schemas/TicketMessage'
assert 'lastMessage' not in o['components']['schemas']['SupportTicket'].get('required', [])
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
# The note: at the top of CONTRACT.md, or moved word for word to CHANGELOG.md by a later version (Rule 25).
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.268 (TICKET LIST LAST WORDS' in notes and 'lastMessage' in notes
print('v0.18.268 ticket list last words (SupportTicket.lastMessage): ok')
