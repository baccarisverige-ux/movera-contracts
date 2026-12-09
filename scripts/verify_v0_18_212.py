#!/usr/bin/env python3
# v0.18.212 (NEW-CATEGORIES, Lane A job 3): seven normal category rows (five new ids, all off; Booster seat = child_seat,
# Pet = pet), per-country names / lines / seats / features on VehicleCategoryRule, approved vehicle features, no gender
# data (contract.json#newCategories, fixtures/new_categories.json, openapi part 2260). Fails on main, passes here.
import json, re, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 212), 'version 0.18.212 or later'
NC = c['newCategories']
NEW = ['wheelchair', 'premium_electric', 'women_for_women', 'courier', 'transport']
assert NC['since'] == '0.18.212' and NC['newIds'] == NEW
seed = c['categories']['seed']
assert seed[:8] == ['economy', 'comfort', 'premium', 'priority', 'xl', 'electric', 'pet', 'child_seat'], 'old ids unchanged (Rule 21)'
assert set(NEW) <= set(seed) and set(c['categories']['labels']) == set(seed)
assert c['categories']['labels']['pet'] == 'Movera Pet' and c['categories']['labels']['child_seat'] == 'Child Seat', 'old labels in the table unchanged'
pat = re.compile(c['categories']['pattern'])
assert all(pat.fullmatch(k) for k in NEW)
rows = NC['rows']
assert [r['id'] for r in rows] == ['wheelchair', 'child_seat', 'pet', 'premium_electric', 'women_for_women', 'courier', 'transport'], 'seven rows'
assert {r['id'] for r in rows if r['new']} == set(NEW) and {r['id'] for r in rows if not r['new']} == {'child_seat', 'pet'}
for r in rows:
    for k in ('names', 'lines'):
        assert set(r[k]) == {'sv', 'en', 'fr'} and all(1 <= len(v) <= (40 if k == 'names' else 80) for v in r[k].values()), (r['id'], k)
    assert 1 <= r['seats'] <= 8
    if r['new']: assert r['on'] is False, r['id'] + ' ships off'
R = {r['id']: r for r in rows}
assert R['child_seat']['names']['en'] == 'Booster seat' and R['pet']['names']['en'] == 'Pet' and R['courier']['seats'] == 2
assert (R['child_seat']['sign'], R['pet']['sign'], R['premium_electric']['sign']) == ('seat', 'paw', 'bolt')
assert set(NC['signs']) == {'seat', 'paw', 'bolt'} and all(set(v) == {'sv', 'en', 'fr'} for v in NC['signs'].values()), 'spoken sign labels'
VF = NC['vehicleFeatures']
assert VF['list'] == ['wheelchair_space', 'booster_seat', 'pets_ok'] and VF['statuses'] == ['pending', 'approved', 'rejected']
assert set(VF['labels']) == set(VF['list']) and all(set(v) == {'sv', 'en', 'fr'} for v in VF['labels'].values())
assert 'only after admin approval' in VF['approve'] and 'never count' in VF['use'] and 'not even as a fallback' in VF['wheelchair']
assert 'no gender data' in NC['womenForWomen'].lower() and 'OFF by default' in NC['womenForWomen'] and 'no lock' in NC['womenForWomen']
assert 'feature_missing' in c['driverOnboarding']['vehicleRules']['problems']
for r in ('vehicle_feature_unknown', 'vehicle_feature_not_declared'):
    assert NC['errors'][r] == {'status': 400, 'code': 'invalid_request'} and r in c['errors']['reason'], r

# Per-country defaults: the new rows are off; premium_electric = premium's year, electric only; transport = xl; courier 2 seats.
D = c['driverOnboarding']['settings']['defaults']
for cc, d in D.items():
    rr = {r['category']: r for r in d['vehicles']['categories']}
    assert all(rr[k]['on'] is False for k in NEW), cc
    assert rr['premium_electric']['minYear'] == rr['premium']['minYear'] and rr['premium_electric']['fuels'] == ['electric'], cc
    assert rr['transport']['minYear'] == rr['xl']['minYear'] and rr['transport']['minSeats'] == rr['xl']['minSeats'], cc
    assert rr['courier']['minSeats'] == 2 and rr['wheelchair']['features'] == ['wheelchair_space'], cc
    assert all('features' not in rr[k] for k in rr if k != 'wheelchair'), cc + ': only wheelchair needs a feature by default'
    assert 'child_seat' not in rr, cc + ': child_seat stays an extra (no rule row)'

# The fit rule against the fixture (approved features only).
fx = json.load(open('fixtures/new_categories.json'))
assert [r['id'] for r in fx['rows']] == [r['id'] for r in rows] and all(r['activeInZones'] is False for r in fx['rows'] if r['new'])
assert fx['countryDefaults'] == {cc: [r for r in d['vehicles']['categories'] if r['category'] in NEW] for cc, d in D.items()}
def fit(country, car, cat, on):
    rule = dict({r['category']: r for r in D[country]['vehicles']['categories']}[cat], on=on)
    if not rule['on']: return 'category_off'
    if car['year'] < rule['minYear']: return 'year_too_old'
    if car['seats'] < rule['minSeats']: return 'too_few_seats'
    if car['fuel'] not in rule['fuels']: return 'fuel_not_allowed'
    ok = {f['feature'] for f in car['features'] if f['status'] == 'approved'}
    if not set(rule.get('features', [])) <= ok: return 'feature_missing'
    return None
for x in fx['fitCases']:
    p = fit(x['country'], x['car'], x['category'], x['ruleOn'])
    assert (p is None) == x['fits'] and p == x.get('problem'), (x['name'], p)
    assert p is None or p in c['driverOnboarding']['vehicleRules']['problems']
assert {x.get('problem') for x in fx['fitCases']} >= {None, 'feature_missing', 'fuel_not_allowed', 'year_too_old', 'too_few_seats', 'category_off'}
assert sum(x['category'] == 'wheelchair' and not x['fits'] for x in fx['fitCases']) == 3, 'pending, rejected, none never fit'

spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']
P = spec['paths']
assert set(NEW) <= set(S['CategoryId']['x-seed'])
assert S['VehicleFeature']['enum'] == VF['list'] and S['VehicleFeatureState']['properties']['status']['enum'] == VF['statuses']
assert S['Vehicle']['properties']['features']['items']['$ref'].endswith('/VehicleFeatureState') and 'features' not in S['Vehicle'].get('required', [])
assert 'features' not in S['VehicleRequest'].get('required', [])
vcr = S['VehicleCategoryRule']
assert set(vcr['required']) == {'category', 'on', 'minYear', 'minSeats', 'fuels'}, 'new keys optional'
assert {'names', 'lines', 'seats', 'features'} <= set(vcr['properties'])
assert 'names' in S['CategoryCatalog']['properties']['categories']['items']['properties']
a = P['/admin/vehicles/{vehicleId}/features']['put']
assert a['x-permission'] == 'vehicles.edit' and a['requestBody']['content']['application/json']['schema']['$ref'].endswith('/AdminVehicleFeaturesCommand')
assert set(S['AdminVehicleFeaturesCommand']['properties']['decisions']['items']['properties']['decision']['enum']) == {'approve', 'reject'}
assert 'put' in P['/driver/vehicles/{vehicleId}/features'] and P['/driver/vehicles/{vehicleId}/features']['put']['x-actor'] == ['driver']
# No gender data anywhere (owner + Fable R2 condition 1).
BAD = re.compile(r'gender|\bsex\b|^sex$|female|women_only|womenOnly', re.I)
def walk(o, path=''):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'properties' and isinstance(v, dict):
                for name in v:
                    if path.endswith('.DispatchDriverFacts') and name == 'female':
                        assert v[name]['type'] == 'null', 'the old untracked fact stays always null'  # pre-v0.18.212 placeholder, never a value
                        continue
                    assert not BAD.search(name), path + '.' + name
            walk(v, path + '.' + str(k))
    elif isinstance(o, list):
        for x in o: walk(x, path)
walk(spec)
for p in P:
    assert not BAD.search(p), p
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and 'v0.18.212 (new categories' in md
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.212 (new categories; Rule 21 / Rule 25: moved from CONTRACT.md' in ch and 'v0.18.203 (Sentry fix-forward; Fable post-merge review' in ch
print('verify_v0_18_212: new categories ok')
