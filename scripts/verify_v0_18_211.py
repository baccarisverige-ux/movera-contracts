#!/usr/bin/env python3
# v0.18.211 (Home cards, Lane C job 2: default cards, pictures first): optional RiderAppConfig.homeCards { storySeconds,
# switchMs, cards } served only while the country's switch home.cards.serve is on (default off); fixed action list (no URL),
# sv/en/fr texts, ink by contrast, one permanent plan_ahead card, last_card_on; admin /admin/home-cards*, rider image route
# (contract.json#homeCards, fixtures/home_cards.json, openapi part 2250). Fails on main, passes here.
import json, re, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 211), 'version 0.18.211 or later'
H = c['homeCards']
assert H['since'] == '0.18.211'
assert H['kinds'] == ['plan_ahead', 'default'] and H['languages'] == ['sv', 'en', 'fr']
assert H['limits'] == {'title': 40, 'body': 80, 'button': 20, 'alt': 120}
ACT = H['actions']
assert ACT == ['open_schedule', 'open_plan_ride', 'open_safety', 'open_promotion_details'], 'fixed action list'
assert not any('url' in a.lower() or 'link' in a.lower() for a in ACT) and 'no free link or URL' in H['actionRule']
assert H['switch'] == {'name': 'home.cards.serve', 'default': False, 'scope': 'country', 'note': H['switch']['note']}, 'switch default off'
assert H['story']['storySeconds'] == 4 and H['story']['switchMs'] == 900
assert H['ink']['minContrast'] == 4.5 and (H['ink']['black'], H['ink']['white']) == ('#000000', '#FFFFFF')
im = H['image']
assert im['in']['mediaTypes'] == ['image/jpeg', 'image/png', 'image/webp'] and im['in']['maxBytes'] == 8 * 1024 * 1024
assert im['in']['maxPixels'] == 24000000 and im['out']['mediaType'] == 'image/webp'
assert (im['out']['width'], im['out']['height'], im['out']['aspect']) == (456, 608, '3:4') and im['out']['width'] * 4 == im['out']['height'] * 3
assert im['out']['targetBytes'] <= im['out']['maxBytes'] <= 150 * 1024
assert 'EXIF' in im['strip'] and 'GPS' in im['strip'] and 'never stores the original bytes' in im['strip']
E = H['errors']
for r in ('last_card_on', 'plan_ahead_cannot_delete'):
    assert E[r] == {'status': 409, 'code': 'conflict'}, r
assert E['home_card_not_found'] == {'status': 404, 'code': 'not_found'}
for r in ('unknown_action', 'texts_required', 'alt_required', 'bad_colour', 'image_bad_type', 'image_too_big', 'image_too_many_pixels', 'image_missing'):
    assert E[r] == {'status': 400, 'code': 'invalid_request'}, r
    assert r in c['errors']['reason'], r + ' in errors.reason'
assert 'last_card_on' in c['errors']['reason'] and 'plan_ahead_cannot_delete' in c['errors']['reason']
assert 'never deletable' in H['planAhead'] and 'fallback' in H['planAhead'].lower()
assert 'reservationsOn' in H['bookLater'] and 'unchanged' in H['compat']

# The reference save rule against the fixture.
HEX = re.compile(H['colour']['pattern'])
def save(card):
    if card.get('action') not in ACT or 'url' in card: return 'unknown_action'
    if not (isinstance(card.get('colour'), str) and HEX.fullmatch(card['colour'])): return 'bad_colour'
    if card['kind'] == 'default':
        for k in ('title', 'body', 'button'):
            t = card.get(k)
            if not isinstance(t, dict) or set(t) != set(H['languages']): return 'texts_required'
            if not all(isinstance(v, str) and 1 <= len(v.strip()) <= H['limits'][k] for v in t.values()): return 'texts_required'
    if card.get('hasImage'):
        a = card.get('alt')
        if not isinstance(a, dict) or set(a) != set(H['languages']): return 'alt_required'
        if not all(isinstance(v, str) and 1 <= len(v.strip()) <= H['limits']['alt'] for v in a.values()): return 'alt_required'
    return None
fx = json.load(open('fixtures/home_cards.json'))
for case in fx['saveCases']:
    assert save(case['card']) == case['reason'], (case['name'], save(case['card']), case['reason'])
assert {x['reason'] for x in fx['saveCases']} >= {None, 'texts_required', 'unknown_action', 'bad_colour', 'alt_required'}

def lum(h):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)
def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)
def ink(col):
    return '#000000' if ratio(col, '#000000') >= ratio(col, '#FFFFFF') else '#FFFFFF'
for row in fx['ink']:
    assert ink(row['colour']) == row['ink'], row
    assert ratio(row['colour'], row['ink']) >= 4.5, row
# every #RRGGBB reaches 4.5 with one of the two inks (coarse grid of the cube)
for r in range(0, 256, 17):
    for g in range(0, 256, 17):
        for b in range(0, 256, 17):
            col = '#%02X%02X%02X' % (r, g, b)
            assert ratio(col, ink(col)) >= 4.5, col

spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']
P = spec['paths']
for p in ('/admin/home-cards', '/admin/home-cards/settings', '/admin/home-cards/order', '/admin/home-cards/{cardId}', '/admin/home-cards/{cardId}/image', '/rider/home-cards/{cardId}/image'):
    assert p in P, p
assert set(P['/admin/home-cards']) >= {'get', 'post'} and 'put' in P['/admin/home-cards/settings'] and 'put' in P['/admin/home-cards/order']
assert set(P['/admin/home-cards/{cardId}']) >= {'put', 'delete'} and 'post' in P['/admin/home-cards/{cardId}/image'] and 'get' in P['/rider/home-cards/{cardId}/image']
hc = S['HomeCard']
assert hc['properties']['action']['enum'] == ACT and hc['properties']['kind']['enum'] == H['kinds']
assert 'url' not in hc['properties'] and set(hc['required']) == {'id', 'kind', 'order', 'action', 'colour', 'ink'}
assert hc['properties']['ink']['enum'] == ['#000000', '#FFFFFF']
assert 'homeCards' not in S['RiderAppConfig'].get('required', []), 'optional'
assert S['RiderAppConfig']['properties']['homeCards']['allOf'][0]['$ref'].endswith('/RiderHomeCards')
assert 'homeCards' not in json.dumps(S['DriverAppConfig']), 'driver config unchanged'
cfg = json.load(open('fixtures/config/rider_app_config.json'))
cards = cfg['homeCards']['cards']
assert [x['order'] for x in cards] == sorted(x['order'] for x in cards) and cards and all(x['action'] in ACT for x in cards)
assert sum(x['kind'] == 'plan_ahead' for x in cards) <= 1
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and 'v0.18.211 (Home cards' in md
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.211 (Home cards; Rule 21 / Rule 25: moved from CONTRACT.md' in ch and 'v0.18.202 (driver notice groups + Movera messages' in ch
print('verify_v0_18_211: home cards ok')
