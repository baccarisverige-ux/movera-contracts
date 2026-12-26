# v0.18.317: a private note on a support conversation; the conversation stays open and the person never gets the note.
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
o = yaml.load(open('openapi.yaml', encoding='utf-8'), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader))
N = c['supportDesk']['privateNote']
for k in ('rule', 'changesNothing', 'who', 'read', 'person', 'log', 'solve'):
    assert N[k], k
post = o['paths']['/admin/tickets/{ticketId}/note']['post']
assert post['x-permission'] == 'support.reply' and post['x-actor'] == ['admin']
S = o['components']['schemas']
body = S['TicketNoteCommand']
assert body['required'] == ['note'] and (body['properties']['note']['minLength'], body['properties']['note']['maxLength']) == (1, 2000)
item = S['SupportTicket']['properties']['notes']['items']
assert list(item['properties']) == ['adminFirstName', 'at', 'text'] and item['required'] == ['at', 'text']
assert 'notes' not in S['SupportTicket'].get('required', [])
assert o['paths']['/admin/tickets/{ticketId}/solve']['post'], 'solve stays'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.317 (PRIVATE NOTE ON A SUPPORT CONVERSATION' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.317 a private note on a support conversation: ok')
# An ended conversation is not handed to a colleague: the refusal of claim and waiting.
_assign = json.load(open('contract.json', encoding='utf-8'))['supportDesk']['adminCommands']['assign']
assert 'Closed or solved, to an admin -> 409 invalid_transition, reason ticket_not_open' in _assign, _assign
# The clock beside the zone, for staff who may not read the zones.
assert 'countryTimeZones' in c['supportDesk']['timeZone'] and 'never carry it' in c['supportDesk']['timeZone']
for props in (S['SupportTicket']['properties'], S['SupportTicket']['properties']['trip']['properties']):
    assert props['timeZone']['type'] == 'string' and 'zoneId' in props
assert 'timeZone' not in S['SupportTicket'].get('required', []) and 'timeZone' not in S['SupportTicket']['properties']['trip']['required']
