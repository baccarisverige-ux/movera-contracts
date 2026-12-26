#!/usr/bin/env python3
# v0.18.231 (job 19 package C, owner 2026-12-22): the support chat; a blocked rider's limited session; texts of jobs 13 and 17.
import json, re, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 231), 'version 0.18.231 or later'
L = {'sv', 'fr', 'en'}
spec = yaml.safe_load(open('openapi.yaml'))
S, P = spec['components']['schemas'], spec['paths']
SD = c['supportDesk']
# 1-2 automatic messages: a list per country, all OFF at release; {name} only where a staff member is known.
A = SD['autoMessages']
assert A['when'] == ['person_wrote', 'support_took', 'support_silent', 'person_silent', 'finished'] == list(A['whenRules'])
D = A['defaults']
assert [m['when'] for m in D] == A['when'] and len({m['id'] for m in D}) == len(D)
assert all(m['id'] == m['when'] for m in D) and 'have their `when` as their id' in A['ids'] and 'another id' in A['ids']
for m in D:
    assert m['on'] is False, 'off until switched on in the admin'
    assert set(m['text']) == L and all(1 <= len(t) <= 1000 for t in m['text'].values())
    assert ('minutes' in m) == (m['when'] in ('support_silent', 'person_silent')), m['id']
    assert all(('{name}' in t) == (m['when'] == 'support_took') for t in m['text'].values()), m['id']
EN = {m['when']: m['text']['en'] for m in D}
assert EN == {
    'person_wrote': 'Thank you for your message. We have received it and will answer you here as soon as we can.',
    'support_took': 'Hi, I am {name} from Movera Support. I will help you with this.',
    'support_silent': 'Thank you for waiting. We are still working on your question.',
    'person_silent': 'Do you still need help? Just write to us here.',
    'finished': 'Your conversation is now finished. Thank you for contacting Movera. If you need more help, you are welcome to write to us again.',
}, 'the English texts the owner approved'
assert [m['minutes'] for m in D if 'minutes' in m] == [10, 1440]
for w in ('never an answer', 'does not set firstReplyAt', 'waitingSince', 'supportDesk.autoFree'):
    assert w in A['notAnAnswer'], w
AM = S['SupportAutoMessage']
assert AM['required'] == ['id', 'when', 'on', 'text'] and AM['properties']['when']['enum'][:5] == A['when'] and set(AM['properties']['when']['enum'][5:]) <= {'reopened'} and AM['properties']['on']['default'] is False
assert S['TicketMessage']['properties']['auto']['enum'][:5] == A['when'] and set(S['TicketMessage']['properties']['auto']['enum'][5:]) <= {'reopened', 'support_joined', 'ai', 'ai_handed', 'emergency'} and 'auto' not in S['TicketMessage']['required']
assert S['SupportSettings']['required'] == ['country', 'topics'], 'older saves stay valid'
# A chat that becomes free by itself; only a Super admin changes the time.
F = SD['autoFree']
assert F['minutes'] == {'default': 60, 'min': 10, 'max': 1440}
q = S['SupportSettings']['properties']['autoFreeMinutes']
assert (q['default'], q['minimum'], q['maximum']) == (60, 10, 1440)
assert 'super_admin_only' in F['setting'] and 'LATER of SupportTicket.waitingSince' in F['clock'] and 'takenAt' in F['clock'] and 'takenAt' in F['rule'] and 'pending) is never freed' in F['rule'] and 'Nothing is sent to the rider or driver' in F['after']
assert 'by itself' in SD['claimedOnly'] and "'Never'" not in SD['claimedOnly'] and "'Never'" in SD['claimedOnlyBefore'], 'the old Never is kept only as Before'
assert 'never runs out' not in SD['adminCommands']['claim'] and 'never runs out' in SD['adminCommands']['claimBefore']
# Fallback country, finish, stars, views.
assert c['configDefaults']['supportFallbackCountry'] == 'SE' and 'configDefaults.supportFallbackCountry' in SD['fallbackCountry']['note']
o = P['/admin/tickets/{ticketId}/finish']['post']
assert o['x-permission'] == 'support.reply' and 'required' not in S['TicketFinishCommand']
FB = S['TicketFeedback']
assert FB['anyOf'] == [{'required': ['stars']}, {'required': ['text']}] and (FB['properties']['stars']['minimum'], FB['properties']['stars']['maximum']) == (1, 5)
assert S['SupportTicket']['properties']['feedback']['required'] == ['text', 'at'], 'older admins read feedback.text'
assert 'no stars' in SD['feedbackBefore']
new = ('person', 'takenAt', 'notFinished', 'leftAt', 'leftReason', 'leftBy', 'workedBefore', 'unread')
assert all(f in S['SupportTicket']['properties'] and f not in S['SupportTicket']['required'] for f in new)
assert list(S['SupportTicket']['properties']['person']['properties']) == ['firstName', 'blocked'], 'no last name, phone or e-mail'
# Alerts, live events, notice, chat of a finished ride.
K = c['alertDesk']['serverDetection']['kindDefaults']
assert K['ticket_open']['level'] == 'critical' and 'somebody assigned' in K['ticket_open']['rule']
assert not [k for k in K if k.endswith('Before')], 'kindDefaults holds kinds only'
assert 'level info' in c['alertDesk']['ticketOpenBefore'] and 'country' in S['AdminLiveEvent']['properties'] and 'country' not in S['AdminLiveEvent']['required']
assert 'support_reply' in c['chat']['adminMessage']['push'] and c['chat']['adminMessage']['pushBefore'].startswith('Replaced in v0.18.231')
assert 'cannot write on a closed trip' in c['chat']['window'] and 'chat_closed' in c['chat']['window']
# A blocked rider's limited session: a closed list; everything else account_suspended.
R = c['riderModeration']['limitedSession']
assert R['open'] == ['GET /rider/profile', 'GET /support/topics', 'GET /support/tickets', 'POST /support/tickets', 'GET /support/tickets/{ticketId}',
                     'POST /support/tickets/{ticketId}/messages', 'POST /support/tickets/{ticketId}/solved', 'POST /support/tickets/{ticketId}/feedback', 'POST /push/devices', 'POST /push/devices/unregister',
                     'POST /auth/refresh', 'POST /auth/sign-out'], 'exactly these'
marked = {f'{m.upper()} {p}': op['x-limited-session'] for p, item in P.items() for m, op in item.items() if isinstance(op, dict) and 'x-limited-session' in op}
assert marked == {**{x: True for x in R['open']}, **{x: 'running-ride' for x in R['runningRide']['open']}}, 'openapi marks the same calls'
assert not [x for x in R['open'] + R['runningRide']['open'] if re.search(r'quote|payment|card|wallet|promotion|reservation|places|PATCH|raise|upgrade|tip', x)]
for w in ('403 forbidden', 'account_suspended', 'projection = Rider.moderation'):
    assert w in R['refused'], w
assert 'NOT for a closed, deleted or erased account' in R['note'] and "The server never trusts the token's `limited` value." in R['decidedByServer'] and '403 account_suspended, as before' in R['signIn']
assert (R['limits']['maxOpenTickets'], R['limits']['messagesPerDay']) == (3, 20) and 'support_ticket_limit' in R['limits']['rule'] and 'support_message_limit' in R['limits']['rule']
# v0.18.245 added eleven; the first 13 stay as they were.
assert len(R['runningRide']['open']) == len(set(R['runningRide']['open'])) == 24 and R['runningRide']['open'][:13] == c['textsBefore0_18_245']['riderModeration.limitedSession.runningRide.open'] and 'GET /trips/{tripId}/events' in R['runningRide']['open'] and 'closed list' in R['runningRide']['rule']
T = c['alertDesk']['ticketOpenRelease']
assert 'ONCE' in T['step'] and 'audit row' in T['step'] and 'every country' in T['check']
assert len(SD['releaseConditions']['tests']) == 3
for n in ('OtpVerifyRequest', 'ProviderSignInRequest', 'BiometricRefreshRequest'):
    assert S[n]['properties']['limitedSession']['default'] is False and 'limitedSession' not in S[n]['required'], n
for n in ('AuthTokens', 'BiometricSignInTokens'):
    assert 'limited' in S[n]['properties'] and 'limited' not in S[n]['required'], n
# Job 13: the new row's texts beside the old text, which stays word for word. Job 17: the game card.
CP = c['cardPayments']
assert CP['refundDestinationCardTexts']['en'] == 'A card refund goes back to the card; nothing to choose.'
RR = CP['refundDestinationCardRow']
assert set(RR['title']) == set(RR['days']) == L and all('{amount}' in v for v in RR['title'].values())
assert RR['title']['en'] == '{amount} refunded to your card.' and RR['days']['en'] == 'It can take 5–10 days.'
G = [x for x in c['configDefaults']['searchingSheet']['cards'] if x['id'] == 'game'][0]
assert set(G['title'].values()) == {'Movera Race'} and G['text'] == {'sv': 'Väj för bilarna och ta M-mynten.', 'fr': 'Évitez les voitures et attrapez les pièces M.', 'en': 'Dodge the cars and take the M coins.'}
assert 'Movera Park' not in json.dumps({k: v for k, v in c['searchingSheet'].items() if k not in ('note', 'gameBefore')}, ensure_ascii=False)
md, ch = open('CONTRACT.md', encoding='utf-8').read(), open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500
assert '\nv0.18.231 (SUPPORT CHAT' in md + ch
_k = '\nv0.18.226 (DOCUMENT-NUMBERS'
assert _k in ch and _k not in md and 'note moved in v0.18.231' in md
print('v0.18.231 support chat, limited session, jobs 13 and 17: ok')
