#!/usr/bin/env python3
"""v0.18.349 (job TEN OF TEN, owner 2027-01-01): a driver reads a trip's messages and events from his own accept on, and
a call's signal data is not kept after the call ends. Words only; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
y = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 349), c['version']
rule = c['chat']['appStorage']['driverFrom']
for words in ('v0.18.349', 'from his own accept on', 'from his newest accept on', 'message_not_found', 'call_not_found', 'The rider and the admin read as before'):
    assert words in rule, words
for path in ('/trips/{tripId}/messages', '/trips/{tripId}/events'):
    assert rule in y['paths'][path]['get']['description'], path
assert 'driverFrom' in y['paths']['/trips/{tripId}/messages/translate']['post']['description']
signal = c['inAppCalls']['signalling']
for words in ('v0.18.349', 'only while the call is live', 'not kept after it ends', 'endedReason hangup'):
    assert words in signal, words
assert signal in y['paths']['/calls/{callId}/signal']['post']['description']
assert 'hangup' in c['inAppCalls']['endedReasons'], 'an existing reason'
event = y['components']['schemas']['RealtimeEvent']
assert 'signal' in event['properties'] and 'signal' not in event.get('required', []), 'a call_signal event may have no signal'
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.349 (' in md and 'chat.appStorage.driverFrom' in md
print('v0.18.349 ok')
