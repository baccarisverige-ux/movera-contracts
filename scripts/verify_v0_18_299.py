#!/usr/bin/env python3
"""v0.18.299: the staff ticket list (GET /admin/tickets) carries each ticket's newest message as SupportTicket.lastMessage,
and its order, sides, counts; the moment reopened once. The v0.18.268 line of the person's list keeps its text. X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 299), c['version']
sd = c['supportDesk']
s, r, n = sd['staffLastWords'], sd['autoMessages']['added'], sd['staffInbox']
assert s['since'] == r['since'] == n['since'] == '0.18.299'
for w in ('GET /admin/tickets', 'SupportTicket.lastMessage', 'messageId, from, text, at', 'auto', 'adminName', 'no lastMessage', 'not cut'):
    assert w in s['rule'], w
assert 'never' in s['notesNever']
assert r['when'] == ['reopened'] == list(r['whenRules']) and 'reopened' not in sd['autoMessages']['when'], 'not a standard message'
assert 'reopened' not in [m['id'] for m in sd['autoMessages']['defaults']] and 'never puts it' in r['rule']
assert set(r['suggestedText']) == {'en', 'sv', 'fr'} and 'PROPOSED' in r['wording'] and 'never sent' in r['message']
for k, words in {'order': ('default', 'inboxOrder', 'invalid_cursor'), 'personKind': ('whoever opened it', 'origin'), 'counts': ("admin's zones", 'except status, stage and personKind'),
                 'unreadCountForAdmin': ('last staff answer', 'exactly when unreadForAdmin'), 'trip': ('startsAt', 'zoneId'),
                 'stage': ('new', 'ongoing', 'never turns ongoing back', 'one rule', 'Known limit'), 'safetyFirst': ('category safety', 'default order is not changed', 'lost between pages'), 'personErased': ('erased', 'Absent otherwise')}.items():
    assert all(w in n[k] for w in words), k
assert sd['reopenNotice']['since'] == '0.18.299' and 'no push, no notice and no message' in sd['reopenNotice']['rule']
assert sd['lastWords']['since'] == '0.18.268' and sd['lastWords']['notAdmin'] == 'Person views only: GET /admin/tickets is not changed by this line.'
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
t = o['components']['schemas']['SupportTicket']
assert t['properties']['lastMessage']['allOf'][0]['$ref'] == '#/components/schemas/TicketMessage'
assert 'lastMessage' not in t.get('required', []) and 'v0.18.299' in t['properties']['lastMessage']['description']
assert 'v0.18.299' in o['paths']['/admin/tickets']['get']['description']
q = {p['name']: p for p in o['paths']['/admin/tickets']['get']['parameters'] if 'name' in p}
assert q['order']['schema'] == {'type': 'string', 'enum': ['waiting', 'newest'], 'default': 'waiting'} and q['personKind']['schema']['enum'] == ['rider', 'driver'] and q['counts']['schema']['default'] is False
assert not [k for k in ('order', 'personKind', 'counts') if q[k].get('required')]
assert t['properties']['stage']['enum'] == ['new', 'ongoing', 'closed'] == q['stage']['schema']['items']['enum'] and t['properties']['personErased']['type'] == 'boolean'
assert not {'stage', 'personErased'} & set(t.get('required', []))
assert list(t['properties']['trip']['properties']) == ['tripId', 'startsAt', 'zoneId', 'timeZone'] and not {'trip', 'unreadCountForAdmin'} & set(t.get('required', []))
page = o['components']['schemas']['SupportTicketPage']['allOf'][1]
assert sorted(page['properties']['counts']['properties']) == ['driver', 'rider'] and 'counts' not in page.get('required', [])
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.299 (STAFF TICKET LIST: LAST WORDS' in notes
print('v0.18.299 staff ticket list last words, order, sides, counts; reopened: ok')
