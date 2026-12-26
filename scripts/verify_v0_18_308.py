#!/usr/bin/env python3
"""v0.18.308: only a Super admin opens every support conversation; an answer takes a free one; who had it and who ended it.
Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 308), c['version']
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S, P = o['components']['schemas'], o['paths']
sd = c['supportDesk']
a, h = sd['access'], sd['history']
assert a['since'] == h['since'] == '0.18.308'
for k, words in {'rule': ('Super admin opens every one', 'took part', 'free for all', 'Super admin only'),
                 'refused': ('403', 'ticket_held_by_other', 'holder:<first name>', 'ended'),
                 'row': ('canOpen', 'lastMessage is not sent', 'subject is an empty string', 'feedback.text is empty', 'no address'),
                 'search': ('only in tickets he may open',), 'readingTakesNothing': ('never take',), 'answerTakes': ('nobody has takes it', 'the first wins'),
                 'commandRefused': ('ticket_claimed', 'ticket_not_yours'), 'movera': ('nothing is written',),
                 'reopen': ('took part', 'free for all')}.items():
    assert all(w in a[k] for w in words), k
assert list(h['ended']) == ['left', 'ended', 'auto_freed', 'handed_over', 'taken_over', 'unknown']
assert 'never makes up a time' in h['gaps'] and 'the rider and the driver get neither' in h['staffOnly']
assert 'took part can then reopen' in sd['claimedOnly'] and 'any support admin of the ticket\'s country can reopen' in sd['claimedOnlyBefore308']
T = S['SupportTicket']['properties']
assert T['canOpen']['type'] == 'boolean' and T['history']['items']['properties']['ended']['enum'] == list(h['ended'])
assert set(T['endedBy']['properties']) == {'adminFirstName', 'at'}
assert 'empty string' in T['subject']['description'] and 'minLength' not in T['subject'] and 'subject' in S['SupportTicket']['required']
assert not {'canOpen', 'history', 'endedBy'} & set(S['SupportTicket']['required'])
for p in ('/admin/tickets/{ticketId}', '/admin/tickets'):
    assert 'v0.18.308' in P[p]['get']['description'], p
for p in ('/support/tickets', '/support/tickets/{ticketId}'):
    assert 'v0.18.308' not in P[p]['get'].get('description', ''), p
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.308 (WHO OPENS A CONVERSATION' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.308 who opens a support conversation, an answer takes it, who had it: ok')
