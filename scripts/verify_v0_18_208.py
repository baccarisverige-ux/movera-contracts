#!/usr/bin/env python3
# v0.18.208 (choose-ride redesign, job 1 contract step C-1): the category badge (CategoryDef.badge, CategoryBadgeInput,
# PUT /admin/categories/{categoryId}/badge, RiderAppConfig.catalog.categories[].badge, PricingDocument.categoryBadge.serve
# = pricing.category.badge.serve default false) and the account ride profile (Rider.rideProfile,
# RiderProfileUpdate.rideProfile personal|business). contract.json#categoryBadge, #rideProfile,
# fixtures/category_badge.json, fixtures/compat/rider_app_config_released.json, openapi part 2220. Fails on main.
import json, re, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 208), 'version 0.18.208 or later'
B = c['categoryBadge']
spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']
P = spec['paths']
fx = json.load(open('fixtures/category_badge.json'))
HEX = re.compile(B['hex']['pattern'])


def lum(h):
    def ch(v):
        v = v / 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (int(h[k:k + 2], 16) for k in (1, 3, 5))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def ink(h):
    lt, dk = B['ink']['light'], B['ink']['dark']
    return lt if ratio(h, lt) >= ratio(h, dk) else dk


def badge_ok(x):
    """Reference check of one CategoryBadgeInput; returns None or the 400 reason."""
    if not isinstance(x, dict) or not isinstance(x.get('on'), bool) or not isinstance(x.get('always'), bool):
        return 'invalid_badge_text'
    if not isinstance(x.get('colour'), str) or not HEX.fullmatch(x['colour']):
        return 'invalid_colour'
    if 'preset' in x and x['preset'] not in B['readyList']:
        return 'invalid_badge_text'
    t = x.get('text')
    if t is None and 'preset' in x:
        return None
    if not isinstance(t, dict) or set(B['languages']) - set(t):
        return 'invalid_badge_text'
    for lg in B['languages']:
        v = t[lg]
        if not isinstance(v, str) or not (B['minChars'] <= len(v.strip()) <= B['maxChars']):
            return 'invalid_badge_text'
    return None


# hex_accepts_mixed_case
assert HEX.fullmatch('#1a2B3c') and B['hex']['stored'] == 'upper-case'
# hex_rejects
for bad in ('pink', '#FFF', '#GGGGGG', '2563EB'):
    assert not HEX.fullmatch(bad), bad
for case in fx['hex']:
    assert bool(HEX.fullmatch(case['in'])) == case['ok'], case
    if case['ok']:
        assert case['stored'] == case['in'].upper(), case
assert S['HexColour']['pattern'] == B['hex']['pattern'] and S['HexColour']['type'] == 'string'
print('verify_v0_18_208: hex ok')
# text_rejects_25_chars / text_requires_sv_en_fr
assert B['maxChars'] == 24 and B['minChars'] == 1 and B['languages'] == ['sv', 'en', 'fr']
base = {'on': True, 'always': False, 'colour': '#2563EB'}
assert badge_ok({**base, 'text': {'sv': 'A' * 24, 'en': 'B' * 24, 'fr': 'C' * 24}}) is None
assert badge_ok({**base, 'text': {'sv': 'A' * 25, 'en': 'B', 'fr': 'C'}}) == 'invalid_badge_text'
assert badge_ok({**base, 'text': {'sv': 'A', 'en': 'B'}}) == 'invalid_badge_text'
assert badge_ok({**base, 'text': {'sv': ' ', 'en': 'B', 'fr': 'C'}}) == 'invalid_badge_text'
bt = S['CategoryBadgeText']
assert set(bt['required']) == {'sv', 'en', 'fr'}
for lg in ('sv', 'en', 'fr'):
    assert bt['properties'][lg]['minLength'] == 1 and bt['properties'][lg]['maxLength'] == 24
print('verify_v0_18_208: text ok')
# on_and_always_required_when_badge_present
for n in ('CategoryBadge', 'CategoryBadgeInput'):
    assert {'on', 'always', 'colour'} <= set(S[n]['required']), n
assert set(S['CategoryBadge']['required']) == {'on', 'always', 'text', 'colour'}
assert badge_ok({'always': True, 'colour': '#2563EB', 'preset': 'new'}) is not None
assert badge_ok({'on': True, 'colour': '#2563EB', 'preset': 'new'}) is not None
# preset_must_be_in_ready_list
rl = B['readyList']
assert list(rl) == ['recommended', 'faster', 'popular', 'new', 'eco', 'quiet', 'spacious']
for k, v in rl.items():
    assert set(v) == {'sv', 'en', 'fr'} and all(1 <= len(v[lg]) <= 24 for lg in v), k
assert S['CategoryBadgeInput']['properties']['preset']['enum'] == list(rl)
assert S['CategoryBadge']['properties']['preset']['enum'] == list(rl)
assert badge_ok({**base, 'preset': 'cheapest'}) == 'invalid_badge_text'
assert badge_ok({**base, 'preset': 'faster'}) is None
for case in fx['inputs']:
    assert badge_ok(case['body']) == case['reason'], case
print('verify_v0_18_208: presence + ready list ok')
# The route, its errors and audit; the badge stays off the old category PUT.
put = P['/admin/categories/{categoryId}/badge']['put']
assert put['operationId'] == 'adminUpdateCategoryBadge' and put['x-permission'] == 'settings.publish'
assert put['requestBody']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/CategoryBadgeInput'}
assert put['responses']['200']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/CategoryDef'}
assert 'badge' not in S['CategoryDefInput']['properties']
assert B['route']['audit']['action'] == 'category.badge.edit' and {'before', 'after', 'freeText', 'adminId', 'at'} <= set(B['route']['audit']['fields'])
for r in ('invalid_colour', 'invalid_badge_text', 'invalid_ride_profile'):
    assert r in c['errors']['reason'], r
assert 'badge' in S['CategoryDef']['properties'] and 'badge' not in S['CategoryDef']['required']
print('verify_v0_18_208: route ok')
# rider_config_example_carries_badge
cat = S['CategoryCatalog']['properties']['categories']['items']
assert cat['properties']['badge'] == {'$ref': '#/components/schemas/CategoryBadge'} and 'badge' not in cat['required']
rc = json.load(open('fixtures/config/rider_app_config.json'))
withb = [x for x in rc['catalog']['categories'] if 'badge' in x]
assert withb and all(badge_ok(x['badge']) is None and set(x['badge']['text']) == {'sv', 'en', 'fr'} for x in withb)
print('verify_v0_18_208: rider config example ok')
# serve_switch_default_false
sw = B['serveSwitch']
assert sw['key'] == 'pricing.category.badge.serve' and sw['default'] is False
assert c['configDefaults']['categoryBadge'] == {'serve': False}
pd = S['PricingDocument']['properties']['categoryBadge']
assert pd['properties']['serve']['default'] is False and 'categoryBadge' not in S['PricingDocument'].get('required', [])
assert B['default'] == '#2563EB' and B['priority'] == ['busy', 'price', 'eta', 'badge']
print('verify_v0_18_208: serve switch ok')
# ink_sweep_all_ge_4_5: dark ink is pure black (Fable r3 fix 1).
assert B['ink']['dark'] == '#000000' and B['ink']['light'] == '#FFFFFF' and B['ink']['minContrast'] == 4.5
qp = B['quickPicks']
assert len(qp) == 8 and qp[0] == B['default'] and all(HEX.fullmatch(h) and h == h.upper() for h in qp)
sweep = ['#%02X%02X%02X' % (r, g, b) for r in range(0, 256, 17) for g in range(0, 256, 17) for b in range(0, 256, 17)]
worst = min(ratio(h, ink(h)) for h in sweep + qp + ['#777777', '#808080'])
assert worst >= 4.5, worst
for case in fx['ink']:
    assert ink(case['colour']) == case['ink'] and ratio(case['colour'], case['ink']) >= 4.5, case
assert ink('#F1F2F4') == '#000000' and ink('#2563EB') == '#FFFFFF'
print('verify_v0_18_208: ink sweep ok (worst %.2f:1)' % worst)
# outline_rule_present (Fable r3 fix 2)
o = B['outlineRule']
assert o['minContrast'] == 3.0 and o['widthPt'] == 1 and o['colour'] == 'ink'
for case in fx['outline']:
    assert (ratio(case['colour'], case['tile']) < o['minContrast']) == case['outline'], case
assert {('#FFFFFF', True), ('#F1F2F4', True), ('#2563EB', False)} <= {(x['colour'], x['outline']) for x in fx['outline']}
print('verify_v0_18_208: outline ok')
# compat_fixture_released_apps (Fable r3 fix 4): every field released apps read keeps its name and type.
cf = json.load(open('fixtures/compat/rider_app_config_released.json'))
released, now = cf['released'], cf['now']
def same_shape(a, b, path=''):
    if isinstance(a, dict):
        assert isinstance(b, dict), path
        for k in a:
            assert k in b, path + '.' + k + ' renamed or removed'
            same_shape(a[k], b[k], path + '.' + k)
    elif isinstance(a, list):
        assert isinstance(b, list) and len(b) == len(a), path
        for k, (x, y) in enumerate(zip(a, b)):
            same_shape(x, y, '%s[%d]' % (path, k))
    else:
        assert type(a) is type(b), path
same_shape(released, now)
added = [x for x in now['catalog']['categories'] if 'badge' in x]
assert added and all(set(x) - {'badge'} == set(y) for x, y in zip(now['catalog']['categories'], released['catalog']['categories']) if 'badge' in x)
print('verify_v0_18_208: compat ok')
# J step 1: Rider.rideProfile / RiderProfileUpdate.rideProfile.
RP = c['rideProfile']
assert RP['values'] == ['personal', 'business'] and RP['default'] == 'personal'
assert RP['error'] == {'status': 400, 'code': 'invalid_request', 'reason': 'invalid_ride_profile'}
rp = S['Rider']['properties']['rideProfile']
assert rp['enum'] == ['personal', 'business'] and rp['default'] == 'personal'
up = S['RiderProfileUpdate']
assert up['properties']['rideProfile']['enum'] == ['personal', 'business'] and up['required'] == ['expectedVersion']
for case in fx['rideProfile']['patch']:
    ok = 'rideProfile' not in case['body'] or case['body']['rideProfile'] in RP['values']
    assert ok == (case['status'] == 200), case
    if ok:
        assert case['after'] == case['body'].get('rideProfile', case['before']), case
assert fx['rideProfile']['getDefault'] == {'rideProfile': 'personal'}
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and 'v0.18.208 (choose-ride badge' in md
print('verify_v0_18_208: ride profile ok')
