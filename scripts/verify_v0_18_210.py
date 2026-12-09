#!/usr/bin/env python3
# v0.18.210 (rider groups; Lane C job 1, Rules plan/LANE-C-JOB1-STEPS-S2.md): contract.json#riderGroups,
# fixtures/rider_groups.json, openapi part 2240. Red tests of step C-1: rule_keys_enum_has_no_private_data,
# built_in_read_only, max_riders_positive, no_promotion_or_dates_fields, preview_shape, waiting_state_in_members.
# Fails on main, passes here.
import json, re, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 210), 'version 0.18.210 or later'
G = c['riderGroups']
assert G['since'] == '0.18.210'
K = G['ruleKeys']
spec = yaml.safe_load(open('openapi.yaml'))
S, P = spec['components']['schemas'], spec['paths']

# rule_keys_enum_has_no_private_data: the enum is the allowed list, no private data, 6 menu groups.
enum = S['RiderGroupRuleKey']['enum']
assert enum == list(K) and len(enum) == 26, 'ruleKeys = the 26 filters of riders-groups-filters.png'
banned = re.compile(r'^(age|birth\w*|gender|sex|nation\w*|ethnic\w*|relig\w*|health|address|home|work|saved|coordinates?|lat|lng)$', re.I)
assert not [k for k in enum if any(banned.match(w) for w in k.split('_'))], 'a private-data key in ruleKeys'
for f in ('age', 'gender', 'birthDate', 'nationality', 'address', 'home', 'work'):
    assert f in G['forbiddenKeys'], f
assert not set(enum) & set(G['forbiddenKeys'])
assert G['groupsOf'] == ['rides', 'money', 'activity', 'quality', 'place', 'app']
assert {v['group'] for v in K.values()} == set(G['groupsOf'])
assert [k for k, v in K.items() if v['group'] == 'place'] == ['zone', 'top_pickup_zone', 'top_dropoff_zone']
for k in ('zone', 'top_pickup_zone', 'top_dropoff_zone'):
    assert 'completed' in K[k]['source'] and 'zone' in K[k]['source'], k
assert 'phone prefix' in G['riderCountry'] and 'Erased' in G['riderCountry']
assert 'Home' in G['privacy'] and 'Uppsala' in G['privacy'] and 'logs' in G['privacy'] and 'erasure' in G['privacy']

# built_in_read_only: one definition (the server's); writes refused.
B = G['builtIns']
assert [k for k in B if k != 'note'] == ['new', 'loyal', 'inactive']
assert 'built_in_group' in G['errors']['409'] and 'built_in_group' in S['RiderGroupUpdate']['description']
assert 'one definition' in B['note'].lower() and 'server' in B['note']
assert S['RiderGroup']['properties']['builtInKey']['enum'] == ['new', 'loyal', 'inactive']

# max_riders_positive
for n in ('RiderGroupCreate', 'RiderGroupUpdate', 'RiderGroup', 'RiderGroupPreviewRequest'):
    m = S[n]['properties']['maxRiders']['oneOf']
    assert m[0]['minimum'] == 1 and m[1] == {'type': 'null'}, n
assert 'maxRiders' not in S['RiderGroupCreate']['required']

# no_promotion_or_dates_fields: a group has no promotion and no dates (owner :241-242).
bad = re.compile(r'promo|discount|start|end|date|valid|expire', re.I)
for n in ('RiderGroupCreate', 'RiderGroupUpdate'):
    assert not [p for p in S[n]['properties'] if bad.search(p)], n
assert not [p for p in S['RiderGroup']['properties'] if p not in ('createdAt', 'updatedAt', 'lastCountedAt') and re.search(r'promo|discount|date|valid|expire|startsAt|endsAt', p, re.I)]
assert S['RiderGroup']['properties']['usedBy']['items'] == {'$ref': '#/components/schemas/RiderGroupUse'}, 'usedBy names promotions, carries none'

# preview_shape
pv = S['RiderGroupPreview']
assert set(pv['required']) == {'matches', 'placesLeft', 'waiting', 'avgRidesPerMonth', 'avgSpentPerMonth', 'avgRating', 'countedAt'}
assert 'examples' not in pv['required'] and pv['properties']['examples']['maxItems'] == 3
assert 'group_too_broad' in G['errors']['400'] and 'preview_rate_limited' in G['errors']['429']
assert '3 s' in G['preview'] and '5 previews a minute' in G['preview'] and 'riders.viewSensitive' in G['preview']
assert '/admin/rider-groups/preview' in P and 'post' in P['/admin/rider-groups/preview']

# waiting_state_in_members
assert S['RiderGroupMember']['properties']['state']['enum'] == ['member', 'waiting']
assert 'name' not in S['RiderGroupMember']['required']
assert S['RiderGroup']['properties']['whenFull']['enum'] == ['wait_list']

# Routes and permissions.
want = {('/admin/rider-groups', 'get'): 'riders.read', ('/admin/rider-groups', 'post'): 'riders.promotions',
        ('/admin/rider-groups/{groupId}', 'get'): 'riders.read', ('/admin/rider-groups/{groupId}', 'put'): 'riders.promotions',
        ('/admin/rider-groups/{groupId}', 'delete'): 'riders.promotions', ('/admin/rider-groups/preview', 'post'): 'riders.promotions',
        ('/admin/rider-groups/{groupId}/recount', 'post'): 'riders.promotions', ('/admin/rider-groups/{groupId}/riders', 'get'): 'riders.read',
        ('/admin/rider-groups/settings', 'get'): 'riders.read', ('/admin/rider-groups/settings', 'put'): 'riders.promotions'}
for (path, m), perm in want.items():
    assert P[path][m]['x-permission'] == perm, (path, m)
    assert P[path][m]['x-actor'] == ['admin'], (path, m)
assert not [p for p in P if p.startswith('/rider/') and 'group' in p] and not [p for p in P if p.startswith('/driver/') and 'rider-group' in p], 'admin only'
assert c['configDefaults']['riderGroups'] == {'nightlyRecountOn': False, 'recountHourLocal': 3, 'runSeconds': 60}, 'ships OFF'

# The reference rule check and match (the server's rules.ts and the admin's groupRules.ts do the same).
L = G['limits']
LANGS = c['languages']['values']
def check(rule):
    k = rule.get('key')
    if k not in K: return 'filter_not_allowed'
    spec_ = K[k]
    if set(rule) - {'key', 'op', 'value', 'periodDays', 'categoryIds'}: return 'invalid_group_rule'
    if rule.get('op') not in spec_['ops']: return 'invalid_group_rule'
    pd = rule.get('periodDays')
    if pd is not None and (not spec_['period'] or pd not in G['periodDays']): return 'invalid_group_rule'
    if ('categoryIds' in rule) != (spec_.get('needs') == 'categoryIds'): return 'invalid_group_rule'
    v, t = rule.get('value'), spec_['valueType']
    num = isinstance(v, (int, float)) and not isinstance(v, bool)
    ok = {
        'count': num and v >= 0 and float(v).is_integer(), 'money': num and v >= 0 and float(v).is_integer(), 'days': num and v >= 0 and float(v).is_integer(),
        'number': num and v >= 0, 'rating': num and 1 <= v <= 5, 'boolean': isinstance(v, bool),
        'zoneIds': isinstance(v, list) and 1 <= len(v) <= 50 and all(isinstance(z, str) for z in v),
        'languages': isinstance(v, list) and 1 <= len(v) <= 3 and all(x in LANGS for x in v),
        'platform': (v in ('ios', 'android')) if rule['op'] == 'eq' else (isinstance(v, list) and len(v) >= 1 and all(x in ('ios', 'android') for x in v)),
        'version': isinstance(v, str) and re.fullmatch(r'\d+(\.\d+){0,3}', v) is not None,
    }[t]
    return None if ok else 'invalid_group_rule'
fx = json.load(open('fixtures/rider_groups.json'))
for r in fx['rejected']:
    assert check(r['rule']) == r['reason'], r
for r in fx['accepted']:
    assert check(r) is None, r

def metric(m, rule):
    return m.get(rule['key'] + ('@%d' % rule['periodDays'] if rule.get('periodDays') else ''))
def matches(m, rules):
    for r in rules:
        v = metric(m, r)
        if r['key'] == 'last_ride_days_ago' and v is None:
            if r['op'] == 'gte': continue
            return False
        if v is None: return False
        if r['op'] == 'gte' and not v >= r['value']: return False
        if r['op'] == 'lte' and not v <= r['value']: return False
        if r['op'] == 'eq' and v != r['value']: return False
        if r['op'] == 'in' and not (set(v) & set(r['value']) if isinstance(v, list) else v in r['value']): return False
    return True
FAR = '9999-12-31T00:00:00Z'
for g in fx['groups']:
    rules = B[g['builtInKey']]['rules'] if 'builtInKey' in g else g['rules']
    for r in rules: assert check(r) is None, r
    riders = [dict(x, metrics={**x['metrics'], **g.get('changed', {}).get(x['riderId'], {})}) for x in fx['riders']]
    hit = sorted((x for x in riders if matches(x['metrics'], rules)), key=lambda x: (x['firstMatchedAt'] or FAR, x['riderId']))
    mx = g.get('maxRiders')
    mem, wait = hit[:mx] if mx else hit, hit[mx:] if mx else []
    assert [x['riderId'] for x in mem] == g['expect']['members'], (g['name'], [x['riderId'] for x in mem])
    assert [x['riderId'] for x in wait] == g['expect']['waiting'], g['name']

md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and 'v0.18.210 (rider groups' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('verify_v0_18_210: rider groups ok')
