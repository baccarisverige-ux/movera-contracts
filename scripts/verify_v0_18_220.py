#!/usr/bin/env python3
# v0.18.220 (silent while online): DriverAppConfig.offers.autoOffline.silentExcludeSeconds (20-120, default 35) and
# silentPushSeconds (40-300, default 75), both kept keys; the exclude rule, the one still_online push and its texts
# (contract.json#silentWhileOnline, fixtures/silent_while_online.json, openapi part 2230). Fails on main, passes here.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 220), 'version 0.18.220 or later'
W = c['silentWhileOnline']
R = W['settingRanges']
assert W['since'] == '0.18.220' and W['pushKind'] == 'still_online' and W['jobEverySeconds'] == 15
assert R == {'silentExcludeSeconds': {'min': 20, 'max': 120, 'default': 35}, 'silentPushSeconds': {'min': 40, 'max': 300, 'default': 75}}
assert c['configDefaults']['silentExcludeSeconds'] == 35 and c['configDefaults']['silentPushSeconds'] == 75
assert c['configDefaults']['noFixMinutesBeforeOffline'] == 5, 'the offline rule is unchanged'
assert W['pushDeepLink'] == c['driverHome']['setOffline']['deepLink'], 'the existing deep link'
for k in ('note', 'silent', 'exclude', 'liveMap', 'push', 'settings', 'offline', 'oldApps', 'unchanged', 'admin', 'driverApp', 'riderApp'):
    assert isinstance(W[k], str) and W[k], k
for part in ('title', 'body'):
    assert set(W['pushText'][part]) == {'sv', 'fr', 'en'} and all(W['pushText'][part].values()), part
assert W['pushText']['title']['en'] + ' — ' + W['pushText']['body']['en'][0].lower() + W['pushText']['body']['en'][1:] == "You're still online — open Movera to keep getting rides"
kept = c['configDocs']['keptKeys']['driver_app_config']
assert kept[-2:] == ['offers.autoOffline.silentExcludeSeconds', 'offers.autoOffline.silentPushSeconds'], 'both new keys are kept keys'
assert c['staleFix']['receivedWithinSeconds'] == R['silentExcludeSeconds']['max'] == 120, '120 s stays the longest value'

# The cases agree with a reference implementation of the two rules.
fx = json.load(open(W['cases']))
D = fx['defaults']
assert (D['silentExcludeSeconds'], D['silentPushSeconds'], D['noFixMinutes']) == (35, 75, 5)
assert len(fx['cases']) >= 12
for k in fx['cases']:
    ex = k.get('silentExcludeSeconds', D['silentExcludeSeconds']); pu = k.get('silentPushSeconds', D['silentPushSeconds'])
    assert R['silentExcludeSeconds']['min'] <= ex <= R['silentExcludeSeconds']['max'] and R['silentPushSeconds']['min'] <= pu <= R['silentPushSeconds']['max'] and pu > ex, k['name']
    s = k['silentForSeconds']
    online = not k.get('offline') and not k.get('onTrip')
    counts = s < ex and not k.get('offline')
    push = online and s >= pu and s < D['noFixMinutes'] * 60 and not k.get('pushedThisSilence')
    assert counts is k['counts'] and push is k['pushNow'], k['name']
assert any(k['pushNow'] for k in fx['cases']) and any(k.get('pushedThisSilence') and not k['pushNow'] for k in fx['cases'])

spec = yaml.safe_load(open('openapi.yaml'))
AO = spec['components']['schemas']['DriverAppConfig']['properties']['offers']['properties']['autoOffline']
for k, r in R.items():
    p = AO['properties'][k]
    assert (p['type'], p['minimum'], p['maximum'], p['default']) == ('integer', r['min'], r['max'], r['default']), k
    assert k not in AO.get('required', []), k
assert 'noFixMinutes' in AO['properties']
assert 'silentExcludeSeconds' in spec['paths']['/rider/nearby-vehicles']['get']['description']
assert 'silentExcludeSeconds' in spec['components']['schemas']['LiveDriver']['properties']['stale']['description'], 'the live map stale flag follows the setting'
assert 'stale flag' not in W['unchanged']
sample = json.load(open('fixtures/config/driver_app_config.json'))
assert 'silentExcludeSeconds' not in sample['offers']['autoOffline'], 'the sample document is unchanged (missing = the defaults)'

md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.220 (silent while online' in md + ch
assert '\nv0.18.205 (guest booking' not in md and '\nv0.18.205 (guest booking' in ch, 'the v0.18.205 note moved word for word'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.220 ok')
