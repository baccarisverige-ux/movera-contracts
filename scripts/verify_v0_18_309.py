#!/usr/bin/env python3
"""v0.18.309: optional EarningsReport.onlineSeconds, the driver's seconds online in the whole asked time. Periods are not
changed. Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 309), c['version']
t = c['driverOnlineTime']
for k, words in {'field': ('whole asked time', 'exactly the days'), 'counting': ('good places', 'online or on_trip', '120 seconds', "server's clock"),
                 'storage': ('is shared', 'same transaction', 'at most 4 extra rows'), 'exactness': ('never too high', '15 minutes'),
                 'unknown': ('never 0', 'before the server started'), 'erase': ('removes',)}.items():
    for w in words:
        assert w in t[k], (k, w)
assert c['bonusCampaigns']['counting']['gapMaxSeconds'] == 120
S = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))['components']['schemas']
p = S['EarningsReport']['properties']['onlineSeconds']
assert p['type'] == 'integer' and p['minimum'] == 0 and 'onlineSeconds' not in S['EarningsReport']['required']
assert 'onlineSeconds' not in S['EarningsPeriod']['properties']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.309 (DRIVER ONLINE TIME' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.309 online time in GET /driver/earnings: ok')
