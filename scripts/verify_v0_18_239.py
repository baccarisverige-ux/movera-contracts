#!/usr/bin/env python3
# v0.18.239 (Fable 3, support safety): SOS and ride check of a blocked rider after the ride, limited sign-in, 8 Radar trips.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 239), 'version 0.18.239 or later'
L = c['riderModeration']['limitedSession']
R = L['runningRide']
assert "as long as they are open for any rider, also after the ride has ended" in R['afterEnd'] and "Only the route's own time rule decides" in R['afterEnd']
assert 'except the SOS and the ride check (afterEnd)' in R['rule'] and R['ruleBefore0_18_239'].startswith('Replaced in v0.18.239')
# v0.18.243 corrected the sentence: only the Face ID of the other phones ends
assert "ends the Face ID of the rider's other phones, exactly as a normal rider sign-in does" in L['signIn'] and 'does not end their open sessions' in L['signIn'] and 'enrols no Face ID' in L['signIn'] and 'changes nothing on the account' not in L['signIn']
assert L['signInBefore0_18_239'].startswith('Replaced in v0.18.239')
assert c['textsBefore0_18_245']['dispatch.radarListMax.rule'] == 'The server never sends more than 8 Radar trips.' and c['dispatch']['radarListMax']['max'] == 8 == c['configDefaults']['offers']['radarApp']['full']
Y = yaml.safe_load(open('openapi.yaml'))
for p in ('sos', 'ride-check'):
    o = Y['paths']['/rider/trips/{tripId}/' + p]['post']
    assert R['afterEnd'] in o['description'] and o['x-limited-session'] == 'running-ride', p
for n in ('OtpVerifyRequest', 'ProviderSignInRequest'):
    assert L['signIn'] in Y['components']['schemas'][n]['properties']['limitedSession']['description'], n
md, ch = open('CONTRACT.md', encoding='utf-8').read(), open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.239 (SUPPORT SAFETY' in md + ch
_k = '\nv0.18.232 (SEARCH LIMIT'
assert _k in ch and _k not in md and 'note moved in v0.18.239' in md
print('v0.18.239 support safety: ok')
