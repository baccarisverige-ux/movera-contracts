#!/usr/bin/env python3
# v0.18.226 P1b (fix-plan step 10, owner Q3 2026-12-16 AGENT + "collect details"): contract.json#sellerDetails, the
# legal company's vatNumber, the reminder seller_details_missing, Fleet.vatNumber / FleetCompany.vatNumber and the
# seller-details routes (openapi part 2345). Fails before v0.18.226, passes here. The reference rules below are the
# ones the server and the apps follow; the examples in contract.json#sellerDetails.examples must agree with them.
import json, re, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 226), 'version 0.18.226 or later'
SD = c['sellerDetails']
assert SD['since'] == '0.18.226'
for k in ('note', 'who', 'fields', 'normalise', 'driverRead', 'driverWrite', 'fleetVat', 'startCompany', 'adminRead', 'adminWrite',
          'adminFleetVat', 'history', 'audit', 'privacy', 'erase', 'joinFleet', 'reminder', 'agent'):
    assert isinstance(SD[k], str) and SD[k], k
assert set(SD['validation']) == {'SE', 'FR', 'other'}
assert set(SD['apps']) == {'driver', 'admin', 'server', 'rider'}
assert 'seller_is_fleet' in SD['driverWrite'] and 'expectedVersion' in SD['driverWrite']
assert 'drivers.viewSensitive' in SD['history'] and 'drivers.viewSensitive' in SD['adminRead']
assert 'last 4' in SD['audit'] and 'never' in SD['privacy']
assert 'KEPT' in SD['joinFleet']
assert '0.18.226' in SD['reminder'] and 'never blocks' in SD['reminder']
REASONS = ['seller_name_required', 'seller_address_required', 'invalid_org_number', 'invalid_vat_number', 'vat_org_mismatch',
           'seller_is_fleet', 'not_fleet_owner', 'reason_required', 'version_mismatch']
assert SD['reasons'] == REASONS, SD['reasons']
for r in REASONS:
    t = SD['texts']['reasons'][r]
    assert set(t) == {'sv', 'fr', 'en'} and all(t.values()), r
for k in ('title', 'legalName', 'orgNumberSE', 'orgNumberFR', 'orgNumberOther', 'vatNumber', 'vatOptional', 'line1', 'postalCode', 'city',
          'save', 'fromFleet', 'whyNeeded', 'saved'):
    t = SD['texts'][k]
    assert set(t) == {'sv', 'fr', 'en'} and all(t.values()), k

# Reference rules (contract.json#sellerDetails.normalise / validation).
def luhn(d):
    total = 0
    for i, ch in enumerate(reversed(d)):
        x = int(ch) * (2 if i % 2 else 1)
        total += x - 9 if x > 9 else x
    return total % 10 == 0
def org(raw, country):
    t = raw.strip()
    if country not in ('SE', 'FR'):
        return t if 0 < len(t) <= 32 else None
    d = re.sub(r'[\s.\-]', '', t)
    if country == 'SE':
        if re.fullmatch(r'(16|19|20)\d{10}', d): d = d[2:]
        return d[:6] + '-' + d[6:] if re.fullmatch(r'\d{10}', d) and luhn(d) else None
    if not re.fullmatch(r'\d{9}|\d{14}', d): return None
    if len(d) == 14 and d.startswith('356000000'): return d if sum(map(int, d)) % 5 == 0 else None
    return d if luhn(d[:9]) and luhn(d) else None
def vat(raw, country, org_number):
    v = re.sub(r'[\s.\-]', '', raw).upper()
    if v == '': return ('none', None)
    if country == 'SE':
        if not re.fullmatch(r'SE\d{12}', v) or not v.endswith('01') or org(v[2:12], 'SE') is None: return ('invalid_vat_number', None)
        if org_number is not None and v[2:12] != org_number.replace('-', ''): return ('vat_org_mismatch', None)
        return ('ok', v)
    if country == 'FR':
        m = re.fullmatch(r'FR([0-9A-HJ-NP-Z]{2})(\d{9})', v)
        if not m or not luhn(m.group(2)): return ('invalid_vat_number', None)
        if m.group(1).isdigit() and int(m.group(1)) != (12 + 3 * (int(m.group(2)) % 97)) % 97: return ('invalid_vat_number', None)
        if org_number is not None and m.group(2) != org_number[:9]: return ('vat_org_mismatch', None)
        return ('ok', v)
    return ('ok', v) if re.fullmatch(r'[A-Z0-9]{2,32}', v) else ('invalid_vat_number', None)
ex = SD['examples']
for e in ex['orgNumber']:
    assert org(e['input'], e['country']) == e['canonical'], e
for e in ex['vatNumber']:
    got = vat(e['input'], e['country'], e.get('orgNumber'))
    assert got[0] == e['result'] and (e['result'] != 'ok' or got[1] == e['canonical']), (e, got)
assert any(e['canonical'] is None for e in ex['orgNumber']) and any(e['result'] == 'vat_org_mismatch' for e in ex['vatNumber'])

# Reminder, legal company.
RM = c['driverOnboarding']['reminders']
assert 'seller_details_missing' in RM['kinds'] and 'due_soon' in RM['kinds']['seller_details_missing'] and 'seller_details' in RM['fixTargets']
assert set(RM['texts']['seller_details_missing']) == {'sv', 'fr', 'en'}
assert set(RM['texts']['actions']['seller_details']) == {'sv', 'fr', 'en'}
assert 'vatNumber' in c['legal']['company'] and 'v0.18.226' in c['legal']['company']

spec = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S, Pa = spec['components']['schemas'], spec['paths']
assert spec['info']['version'] == c['version']
assert 'vatNumber' in S['LegalCompany']['properties']
for name in ('Fleet', 'FleetCompany'):
    assert 'vatNumber' in S[name]['properties'] and 'vatNumber' not in S[name].get('required', []), name
D = S['SellerDetails']
assert D['required'] == ['legalName', 'orgNumber', 'address'] and 'vatNumber' in D['properties']
assert S['SellerAddress']['required'] == ['line1', 'country']
assert S['SellerDetailsInput']['required'] == ['legalName', 'orgNumber', 'address'] and S['SellerAddressInput']['required'] == ['line1', 'postalCode', 'city', 'country']
V = S['SellerDetailsView']
assert V['required'] == ['source', 'editable', 'vatEditable', 'missing', 'version', 'details'] and V['properties']['source']['enum'] == ['own', 'fleet']
assert S['SellerDetailsCommand']['required'] == ['expectedVersion', 'details']
assert S['AdminSellerDetailsCommand']['required'] == ['expectedVersion', 'details', 'reason']
assert S['FleetVatNumberCommand']['required'] == ['expectedVersion', 'vatNumber']
assert S['AdminFleetVatNumberCommand']['required'] == ['expectedVersion', 'vatNumber', 'reason']
want = {
    ('/driver/seller-details', 'get'): (['driver'], None), ('/driver/seller-details', 'put'): (['driver'], None),
    ('/driver/fleet/vat-number', 'put'): (['driver'], None),
    ('/admin/drivers/{driverId}/seller-details', 'get'): (['admin'], 'drivers.read'),
    ('/admin/drivers/{driverId}/seller-details', 'put'): (['admin'], 'drivers.activate'),
    ('/admin/drivers/{driverId}/seller-details/history', 'get'): (['admin'], 'drivers.viewSensitive'),
    ('/admin/fleets/{fleetId}/vat-number', 'put'): (['admin'], 'drivers.activate'),
    ('/admin/fleets/{fleetId}/vat-number/history', 'get'): (['admin'], 'drivers.viewSensitive'),
}
for (p, m), (actors, perm) in want.items():
    o = Pa[p][m]
    assert o['x-actor'] == actors and o.get('x-permission') == perm, (p, m)
    if m == 'put': assert {'$ref': '#/components/parameters/IdempotencyKey'} in o['parameters'], (p, m)
assert 'seller_details_missing' in S['DriverReminder']['properties']['kind']['enum'] and 'seller_details' in S['ReminderFix']['properties']['target']['enum']
t = open('CONTRACT.md', encoding='utf-8').read()
assert t.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.226 P1b (SELLER-DETAILS' in t
print('v0.18.226 seller details: ok')
