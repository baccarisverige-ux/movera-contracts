#!/usr/bin/env python3
# v0.18.192 (owner 2026-11-30 "Ok so now build"): the rider searching sheet v2 (Smart-Stack cards, Movera Park game,
# popup image) and its per-zone settings (contract.json#searchingSheet, RiderAppConfig.searchingSheet, openapi part 2070).
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 192), 'version 0.18.192 or later'
f = c['searchingSheet']
assert f['since'] == '0.18.192'
for k in ('note', 'sheet', 'raise', 'addressCard', 'stack', 'game', 'popup', 'setting', 'image', 'server', 'admin', 'driver'):
    assert isinstance(f[k], str) and f[k], k
d = c['configDefaults']['searchingSheet']
assert d['autoAdvanceSeconds'] == 10 and d['gameOn'] is True and d['popupImage'] is None
assert [x['id'] for x in d['cards']] == ['safety', 'payment', 'places', 'game'], 'owner order'
for card in d['cards']:
    assert card['on'] is True and card['image'] is None
    for part in ('title', 'text', 'button'):
        assert set(card[part]) == {'sv', 'fr', 'en'} and all(card[part].values()), (card['id'], part)
assert d['cards'][0]['title']['sv'] == 'Din trygghet' and d['cards'][3]['button']['sv'] == 'Spela'
assert 'radar' in f['sheet'].lower() and '#16A34A' in f['sheet']
spec = yaml.safe_load(open('openapi.yaml'))
sc = spec['components']['schemas']
assert sc['RiderAppConfig']['properties']['searchingSheet'] == {'$ref': '#/components/schemas/SearchingSheetSettings'}
ss = sc['SearchingSheetSettings']['properties']
assert ss['autoAdvanceSeconds']['default'] == 10 and ss['gameOn']['default'] is True
assert sc['SearchingSheetCard']['properties']['id']['enum'] == ['safety', 'payment', 'places', 'game']
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
assert '\nv0.18.192 (searching sheet' in md + ch, 'note'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.192 ok')
