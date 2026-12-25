#!/usr/bin/env python3
"""v0.18.303 (SAFETY): the driver's phone is silent on a ride: one push to the driver; behind a zone switch, off by default,
a staff mark and one rider push before pickup. Words PROPOSED (the owner decides). Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 303), c['version']
s = c['silentOnRide']
assert s['since'] == '0.18.303' and s['settingRanges'] == {'silentRideMinutes': {'min': 2, 'max': 15, 'default': 3}}
assert c['configDefaults']['silentRideOn'] is False and c['configDefaults']['silentRideMinutes'] == 3
for k in ('silentRideOn', 'silentRideMinutes'):
    assert 'offers.autoOffline.' + k in c['configDocs']['keptKeys']['driver_app_config'], k
for t in ('silentPushSeconds', 'once per silence', 'still_online', 'accept to drop-off'):
    assert t in s['driverPush'], t
for t in ('silentRideOn', 'off by default', 'accepted, driver_to_pickup, arrived', 'driverSilentAlert', 'driver_silent', 'nothing is cancelled', 'no other driver', 'no fee'):
    assert t in s['beforePickup'], t
for t in ('30 min', '3 h', 'unchanged'):
    assert t in s['onTrip'], t
assert s['pushText'] == {'title': {'sv': 'Din position är gammal', 'fr': 'Votre position est ancienne', 'en': 'Your position is old'}, 'body': {'sv': 'Öppna Movera', 'fr': 'Ouvrez Movera', 'en': 'Open Movera'}}
r = s['riderPush']
p = c['riderTripPush']
assert r['kind'] == p['kind'] and r['deepLink'] == p['deepLink'] and r['moments'] == ['driver_lost', 'driver_back'] and 'PROPOSED' in r['rule']
assert not set(r['moments']) & set(p['moments'])
for m in r['moments']:
    assert m in p['consent'] and r[m].startswith('v0.18.303'), m
    for part in ('title', 'body'):
        assert set(r['texts'][m][part]) == {'sv', 'fr', 'en'} and all(r['texts'][m][part].values()), (m, part)
assert r['texts']['driver_back']['title'] == p['driverFallback']
old = c['textsBefore0_18_303']
assert c['silentWhileOnline']['unchanged'].startswith(old['silentWhileOnline.unchanged'])
assert p['consent'].startswith(old['riderTripPush.consent'])
z, zwas = c['chat']['adminMessage']['route'], old['chat.adminMessage.route']
assert z.startswith(zwas) and 'the writing admin covers' in z[len(zwas):] and 'keeps its own zone' in z[len(zwas):]
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))['components']['schemas']
a = o['DriverAppConfig']['properties']['offers']['properties']['autoOffline']['properties']
assert a['silentRideOn']['type'] == 'boolean' and a['silentRideOn']['default'] is False
assert (a['silentRideMinutes']['minimum'], a['silentRideMinutes']['maximum'], a['silentRideMinutes']['default']) == (2, 15, 3)
d = o['DriverSilentAlert']
assert 'autoFailAt' in d['properties'] and d['required'] == ['kind', 'silentSince', 'at']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert "v0.18.303 (THE DRIVER'S PHONE SILENT ON A RIDE" in md + open('CHANGELOG.md', encoding='utf-8').read()
print("v0.18.303 the driver's phone silent on a ride: ok")
