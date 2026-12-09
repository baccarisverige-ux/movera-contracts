#!/usr/bin/env python3
# v0.18.206 (CATEGORY-RULES-ANY job 1): any catalog category may have a car rule in the per-country onboarding document;
# compute-on-read (missing seed row = contract default, missing custom row = Off); publish base-year guard; category_in_use
# on publish; rulesImpact; unknown_category on review, PATCH and PUT; archive refused with category_rules_on; read-only
# category audit (contract.json#categoryRulesAny, fixtures/category_rules_any.json, openapi part 2200). Fails on main.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 206), 'version 0.18.206 or later'
R = c['categoryRulesAny']
assert R['since'] == '0.18.206' and R['fixture'] == 'fixtures/category_rules_any.json'
SEED = c['categories']['seed']; EXTRAS = c['driverOnboarding']['vehicleRules']['extraCategories']
FUELS = c['driverOnboarding']['settings']['fuels']
assert EXTRAS == ['child_seat'], 'D7: extras stay fixed'
assert R['offRowDefaults'] == {'on': False, 'minSeats': 'CategoryDef.seats (1-9)', 'fuels': FUELS, 'minYear': 'baseYearBuiltIn'}
assert 'category_off' in R['unknownCategory']['rule'] and 'archived' in R['unknownCategory']['rule'] and 'category_off' in R['computeOnRead']['missingCustom']
assert 'leaves them out' in R['computeOnRead']['rule'] and 'NOT sent' in R['unknownCategory']['paths']['patch'] and 'strict' in R['unknownCategory']['paths']['review']
assert 'built-in ones included' in R['publishRules']['inUse'] and 'amountMinor 0' in R['audit']['route']
assert R['publishRules']['baseYearProblem'] == 'vehicles.<category>: the year cannot be older than <baseYear>'
assert R['archive']['reason'] == 'category_rules_on' and 'category_rules_on' in c['errors']['reason']
assert 'category_rules_on' in c['categoryCatalog']['archive'] and 'category_in_use' in R['publishRules']['inUse']
assert set(R['unknownCategory']['paths']) == {'review', 'patch', 'put'} and R['unknownCategory']['detail'] == 'unknown_category'
assert 'settings.read' in R['audit']['route'] and 'no writes' in R['audit']['route'] and 'settings.read' in R['rulesImpact']['route']
assert 'Rule 21' in R['unknownCategory']['stored'] and 'pricing' in R['pricing']
for k, t in R['texts'].items():
    assert set(t) == {'en', 'sv', 'fr'} and all(t.values()), k
assert R['texts']['categoryRulesOn']['en'] == '<label> is still On for cars in <countries>. Switch it Off in Onboarding settings first.'
assert R['texts']['baseYear']['en'] == 'Year cannot be older than <baseYear>'
assert any('v0.18.206' in r for r in c['driverOnboarding']['settings']['rules'])

fx = json.load(open(R['fixture'], encoding='utf-8'))
DEF = c['driverOnboarding']['settings']['defaults'][fx['country']]['vehicles']['categories']
CAT = {x['id']: x for x in fx['catalog']}
assert any(not x['builtIn'] and 'archivedAt' not in x for x in fx['catalog']), 'a custom category'

def base_builtin(rows):
    ys = [r['minYear'] for r in rows if r['on'] and r['category'] in SEED and r['category'] not in EXTRAS]
    return min(ys) if ys else c['driverOnboarding']['settings']['limits']['minYear'][0]
SEATS = c['driverOnboarding']['settings']['limits']['minSeats']
def read(stored, driver=False):
    """Reference compute-on-read (D1/D2); the driver read leaves out archived rows."""
    by = {r['category']: r for r in stored}
    out = []
    for x in fx['catalog']:
        i = x['id']
        if driver and 'archivedAt' in x: continue
        if i in by: out.append(by[i]); continue
        if 'archivedAt' in x or i in EXTRAS: continue
        if i in SEED: out.append(next(r for r in DEF if r['category'] == i))
        else: out.append({'category': i, 'on': False, 'minYear': base_builtin(stored), 'minSeats': min(max(x['seats'], SEATS[0]), SEATS[1]), 'fuels': FUELS})
    return out
for case in fx['computeOnRead']:
    rows = {r['category']: r for r in read(case['stored'])}
    if 'expectPet' in case: assert rows['pet'] == case['expectPet'] == next(r for r in DEF if r['category'] == 'pet'), case['name']
    if case.get('expectSame'):
        for r in case['stored']: assert rows[r['category']] == r, case['name']
    assert rows['airport_van'] == case['expectCustom'], case['name']
    assert 'child_seat' not in rows and 'old_custom' not in rows

def validate(cat):
    return None if cat in CAT or cat in EXTRAS else 'vehicles.categories: unknown category ' + cat
for v in fx['validate']:
    assert (validate(v['category']) is None) == v['ok'] and (v['ok'] or validate(v['category']) == v['problem']), v
def publish_problem(rule, rows):
    if rule['on'] and rule['category'] not in SEED and rule['minYear'] < base_builtin(rows):
        return R['publishRules']['baseYearProblem'].replace('<category>', rule['category']).replace('<baseYear>', str(base_builtin(rows)))
    return None
for p in fx['publishBaseYear']:
    assert publish_problem(p['rule'], DEF) == p['problem'], p

VAN = {'category': 'airport_van', 'on': True, 'minYear': 2018, 'minSeats': 2, 'fuels': ['electric']}
def assign(car, ids, rows):
    by = {r['category']: r for r in read(rows)}
    out = []
    for i in ids:
        x = CAT.get(i)
        if x is None or 'archivedAt' in x:
            if i not in EXTRAS: out.append(i + ':unknown_category')
            continue
        if i not in by: continue  # an extra: v0.18.3 rules
        r = by[i]
        if not r['on']: p = 'category_off'
        elif car['year'] < r['minYear']: p = 'year_too_old'
        elif car['seats'] < r['minSeats']: p = 'too_few_seats'
        elif car['fuel'] not in r['fuels']: p = 'fuel_not_allowed'
        else: continue
        out.append(i + ':' + p)
    return out
for a in fx['assign']:
    rows = DEF + ([VAN] if 'On 2018' in a.get('rows', '') else [])
    assert assign(a['car'], a['categoryIds'], rows) == a['details'], a
P = fx['paths']
assert P['review'] == {'status': 409, 'code': 'invalid_transition', 'reason': c['driverOnboarding']['vehicleRules']['approvalReason']}
assert P['patch']['reason'] == P['put']['reason'] == c['driverOnboarding']['vehicleRules']['reason']
def patch(vehicle, body):
    ids = body.get('categoryIds')
    if ids is None:
        known = [i for i in vehicle['categoryIds'] if i in CAT and 'archivedAt' not in CAT[i]]
        return (200 if not assign(vehicle, known, DEF) else 400), vehicle['categoryIds']
    d = assign(vehicle, ids, DEF)
    return (400, d) if d else (200, ids)
pn = fx['patchNoIds']
assert patch(pn['vehicle'], pn['patch']) == (pn['status'], pn['categoryIdsAfter']) and 'foo' in pn['categoryIdsAfter']
assert assign(pn['vehicle'], pn['vehicle']['categoryIds'], DEF) == pn['ruleProblems']
pw = fx['patchWithIds']
assert patch(pw['vehicle'], pw['patch']) == (pw['status'], pw['details'])
dr = fx['driverRead']
assert ('old_custom' in {r['category'] for r in read(DEF + dr['stored'])}) == dr['adminHasOldCustom']
assert ('old_custom' in {r['category'] for r in read(DEF + dr['stored'], driver=True)}) == dr['driverHasOldCustom']
zp = fx['zeroPrice']
CP = yaml.safe_load(open('openapi.yaml'))['components']['schemas']['CategoryPricing']['properties']
assert all(k in CP for k in zp['fields'])
amt = lambda v: 0 if v is None or v == 0 else v['amountMinor']
zero = lambda p: p['enabled'] and all(amt(p.get(k)) == 0 for k in zp['fields'])
assert all(isinstance(zp['zero'][k], dict) for k in zp['fields'])
assert zero(zp['zero']) and not zero(zp['notZero'])
su = fx['storedUnknown']
assert su['ruleProblems'] == ['foo:unknown_category'] and su['fitCategoriesHasFoo'] is False
for a in fx['archive']:
    on = sorted(k for k, v in a['rules'].items() if v)
    assert a['allowed'] == (not on)
    if on: assert a['error']['details'] == ['country:' + k for k in on] and a['error']['reason'] == 'category_rules_on'
iu = fx['categoryInUse']
n = sum(1 for t in iu['trips'] if t['country'] == iu['country'] and t['status'] not in c['tripStatus']['terminal'])
assert iu['error']['details'] == [iu['publishSwitchesOff'] + ':' + str(n)] and n == 2 and iu['error']['reason'] == 'category_in_use'

spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']; PA = spec['paths']
for p, m in (('/admin/category-audit', 'get'), ('/admin/config/onboarding/rules-impact', 'get')):
    o = PA[p][m]; assert o['x-permission'] == 'settings.read' and o.get('x-read-only') is True, p
for n_ in ('CategoryAudit', 'RulesImpact'):
    assert n_ in S
assert S['CategoryAudit']['properties']['countries']['items'] == {'$ref': '#/components/schemas/CategoryAuditCountry'} and set(S['CategoryAuditCountry']['required']) == {'country', 'missingSeedRows', 'unknownIds', 'zonesOnWithoutPrice'}
assert 'v0.18.206' in S['VehicleCategoryRule']['description']
for p, m in (('/admin/vehicles/{vehicleId}/review', 'post'), ('/admin/vehicles/{vehicleId}', 'patch'), ('/admin/drivers/{driverId}/categories', 'put')):
    assert 'unknown_category' in PA[p][m]['description'] and 'v0.18.206' in PA[p][m]['description'], p
assert 'category_rules_on' in PA['/admin/categories/{categoryId}/archive']['post']['description']
assert spec['info']['version'] == c['version']
print('v0.18.206 category rules any: ok')

# moreRules (owner 2026-12-09): maxAgeYears, minDoors, bodyTypes, requiredFeatures per category row; per-country switch
# vehicles.moreRulesOn (missing = false, ships OFF); recommended defaults SE / FR; no gender data (Fable condition 1).
M = R['moreRules']
assert M['since'] == '0.18.206' and M['switch']['default'] is False and M['switch']['field'] == 'settings.vehicles.moreRulesOn'
assert M['bodyTypes'] == ['sedan', 'hatchback', 'estate', 'suv', 'mpv', 'van']
assert M['features'] == ['ramp_or_lift', 'wheelchair_restraints', 'child_seat', 'pets_opt_in']
assert c['driverOnboarding']['settings']['limits']['minDoors'] == [2, 5]
for cc, d in c['driverOnboarding']['settings']['defaults'].items():
    assert d['vehicles']['moreRulesOn'] is False, cc + ' ships OFF'
    for r in d['vehicles']['categories']:
        assert not set(r) & {'maxAgeYears', 'minDoors', 'bodyTypes', 'requiredFeatures'}, 'contract defaults unchanged'
import re
def _words(o):
    if isinstance(o, dict): return ' '.join(_words(k) + ' ' + _words(v) for k, v in o.items())
    if isinstance(o, list): return ' '.join(_words(v) for v in o)
    return str(o)
_mtext = _words({k: v for k, v in M.items() if k not in ('noGender', 'note')})
assert not re.search(r'\b(gender|women|woman|female|male)\b', _mtext, re.I), 'no gender data in moreRules'
assert 'NO gender data' in M['note'] and 'gender' in M['noGender']
_LIM = c['driverOnboarding']['settings']['limits']
for cat, by in M['recommendedDefaults'].items():
    assert set(by) == {'SE', 'FR'}, cat
    for cc, r in by.items():
        assert _LIM['minSeats'][0] <= r['minSeats'] <= _LIM['minSeats'][1] and _LIM['minDoors'][0] <= r['minDoors'] <= _LIM['minDoors'][1]
        assert set(r['bodyTypes']) <= set(M['bodyTypes']) and set(r['requiredFeatures']) <= set(M['features'])
        if 'maxAgeYears' in r: assert _LIM['maxAgeYears'][0] <= r['maxAgeYears'] <= _LIM['maxAgeYears'][1]
RD = M['recommendedDefaults']
assert 'maxAgeYears' not in RD['economy']['SE'] and RD['economy']['FR']['maxAgeYears'] == 7
assert (RD['comfort']['SE']['maxAgeYears'], RD['comfort']['FR']['maxAgeYears']) == (6, 5)
assert (RD['premium']['SE']['maxAgeYears'], RD['xl']['SE']['maxAgeYears'], RD['xl']['FR']['maxAgeYears']) == (5, 8, 7)
assert RD['xl']['SE']['minSeats'] == 6 and RD['electric']['SE']['fuels'] == ['electric']
assert RD['pet']['SE']['requiredFeatures'] == ['pets_opt_in'] and RD['child_seat']['FR']['requiredFeatures'] == ['child_seat']
assert 'ramp_or_lift' in RD['wheelchair']['SE']['requiredFeatures']
assert 'NOT legal advice' in M['recommendedNotLaw'] and 'never shown as law' in M['recommendedNotLaw']
for k, t in M['texts'].items():
    if k in ('bodyTypeNames', 'featureNames'):
        assert set(t) == set(M['bodyTypes'] if k == 'bodyTypeNames' else M['features']), k
        for n, tt in t.items(): assert set(tt) == {'en', 'sv', 'fr'} and all(tt.values()), n
    else:
        assert set(t) == {'en', 'sv', 'fr'} and all(t.values()), k
assert not any('law' in v.lower() and 'not' not in v.lower() for v in M['texts']['recommended'].values())

def more_problems(row, car, pets, on, exempt, now):
    """Reference check of the four moreRules fields (the base fields are checked as before)."""
    if not on: return []
    cat, out = row['category'], []
    n = row.get('maxAgeYears')
    if n is not None and car['year'] < now - n and not (exempt and car.get('fuel') in ('hybrid', 'electric')): out.append(cat + ':year_too_old')
    if 'minDoors' in row:
        if car.get('doors') is None: out.append(cat + ':doors_required')
        elif car['doors'] < row['minDoors']: out.append(cat + ':too_few_doors')
    if row.get('bodyTypes'):
        if car.get('bodyType') is None: out.append(cat + ':body_type_required')
        elif car['bodyType'] not in row['bodyTypes']: out.append(cat + ':body_type_not_allowed')
    have = set(car.get('features', [])) | ({'pets_opt_in'} if pets else set())
    out += [cat + ':feature_missing:' + f for f in row.get('requiredFeatures', []) if f not in have]
    return out
MF = fx['moreRules']
for case in MF['cases']:
    got = more_problems(MF['rows'][case['category']], case['car'], case['petsOptIn'], case['moreRulesOn'], case.get('hybridElectricExempt', False), MF['nowYear'])
    assert got == case['problems'], (case['name'], got)
    assert all(p.split(':')[1] in M['checks']['problems'] for p in got)
_VCR = S['VehicleCategoryRule']['properties']
assert _VCR['minDoors']['minimum'] == 2 and _VCR['minDoors']['maximum'] == 5 and _VCR['maxAgeYears']['maximum'] == 30
assert _VCR['bodyTypes']['items'] == {'$ref': '#/components/schemas/VehicleBodyType'} and S['VehicleBodyType']['enum'] == M['bodyTypes']
assert S['VehicleFeature']['enum'] == M['features'] and 'moreRulesOn' in S['OnboardingSettings']['properties']['vehicles']['properties']
assert S['OnboardingSettings']['properties']['vehicles']['properties']['moreRulesOn']['default'] is False
for n_ in ('Vehicle', 'VehicleRequest', 'AdminVehicleUpdate'):
    P = S[n_]['properties']; assert {'doors', 'bodyType', 'features'} <= set(P) and not {'doors', 'bodyType', 'features'} & set(S[n_].get('required', [])), n_
    assert 'pets_opt_in' not in P['features']['items']['enum']
assert 'petsOptIn' in S['DriverPreferences']['properties'] and 'petsOptIn' not in S['DriverPreferences'].get('required', [])
assert not {'minDoors', 'bodyTypes', 'requiredFeatures', 'maxAgeYears'} & set(S['VehicleCategoryRule']['required'])
print('v0.18.206 more rules: ok')
