#!/usr/bin/env python3
# v0.18.240 (plan job 33, Fable 1): the reminder info_session_checking while an identity scan waits for a person.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 240), 'version 0.18.240 or later'
O = c['driverOnboarding']
L, K = O['identityCheck']['line'], O['reminders']['kinds']
k = K['info_session_checking']
for w in ('waiting:', 'waiting_for_movera', 'no fix', 'instead of info_session_waiting', 'only to apps that send X-Contract-Version 0.18.240 or higher', 'switch is on', 'An app from 0.18.237 to 0.18.239 gets info_session_waiting, as before.'):
    assert w in k, w
assert 'info_session_waiting' in K and 'info_session_needed' in K, 'the other two stay'
assert len(L['order']) == 5 and 'info_session_waiting' in L['order'][2] and 'info_session_checking' in L['order'][3] and 'info_session_needed' in L['order'][4]
assert L['checkingSince'] == '0.18.240' and O['identityCheck']['since'] == '0.18.237' and 'checkingSince' in L['order'][3]
assert "never 'How to book your info session'" in L['checking'] and L['orderBefore0_18_240']['note'].startswith('Replaced in v0.18.240')
Y = yaml.safe_load(open('openapi.yaml'))
assert 'info_session_checking' in Y['components']['schemas']['DriverReminder']['properties']['kind']['enum'] and 'v0.18.240' in Y['paths']['/driver/reminders']['get']['description']
md, ch = open('CONTRACT.md', encoding='utf-8').read(), open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.240 (IDENTITY CHECK LINE' in md + ch
_k = '\nv0.18.233 (RIDE CHECK'
assert _k in ch and _k not in md and 'note moved in v0.18.240' in md
print('v0.18.240 identity check line: ok')
