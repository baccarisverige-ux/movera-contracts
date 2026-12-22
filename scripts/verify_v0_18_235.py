#!/usr/bin/env python3
# v0.18.235 (Fable 3, safety): a blocked rider with a going ride can read GET /rider/trips/active.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 235), 'version 0.18.235 or later'
L = c['riderModeration']['limitedSession']
R = L['runningRide']
assert 'GET /rider/trips/active' in R['open'] and 'GET /rider/trips/active' not in L['open'], 'named in runningRide.open'
assert 'returns that ride only' in R['active'] and '204, as for every rider, so the app knows for certain that nothing is going' in R['active'] and '403' not in R['active']
assert R['ruleBefore0_18_235'].startswith('Replaced in v0.18.235')
SD = c['supportDesk']
assert 'A silence message is sent only for a silence that began after the message was switched on or its minutes were changed.' in SD['autoMessages']['silenceStart']
assert 'counts from the LATER of the oldest unanswered message and the time the chat was taken' in SD['autoFree']['clock'] and 'not the time the chat was taken' not in json.dumps(SD)
Y = yaml.safe_load(open('openapi.yaml'))
assert 'counts from the LATER of' in Y['components']['schemas']['SupportSettings']['properties']['autoFreeMinutes']['description']
o = Y['paths']['/rider/trips/active']['get']
assert o['x-limited-session'] == 'running-ride' and 'v0.18.235' in o['description'] and '204, as for every rider' in o['description'].replace('\n', ' ') and '204' in {str(k) for k in o['responses']}
md, ch = open('CONTRACT.md', encoding='utf-8').read(), open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.235 (RUNNING RIDE' in md + ch
_k = '\nv0.18.228 (DEBT-NEGATIVE-WALLET'
assert _k in ch and _k not in md and 'note moved in v0.18.235' in md
print('v0.18.235 running ride: ok')
