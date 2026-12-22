#!/usr/bin/env python3
# v0.18.226 part P1d (DOCUMENT-NUMBERS, owner 2026-12-16): the licence number typed and the "matches the document" tick
# at document approval, the admin's checks / to-do list / licence number edit (contract.json#documentNumbers, openapi
# part 2347). Run by scripts/verify_v0_18_226.py. Fails before v0.18.226, passes here.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 226), 'version 0.18.226 or later'
D = c['documentNumbers']
assert D['since'] == '0.18.226'
for k in ('note', 'licenceNumber', 'confirm', 'renewal', 'notConfirmedAgain', 'oldAdmin', 'privacy', 'read', 'todo', 'adminEdit', 'history', 'erase', 'driverApp', 'riderApp', 'decisionC', 'versionGate', 'plate', 'vat', 'address'):
    assert isinstance(D[k], str) and D[k], k
assert set(D['apps']) == {'server', 'admin', 'driver', 'rider'}
assert D['types'] == {'licenceNumber': ['taxi_traffic_permit', 'vtc_register_certificate'], 'orgNumber': ['company_registration'], 'plate': ['vehicle_registration'], 'vat': ['tax_settings', 'company_registration'], 'address': ['company_registration']}
# P1d-2 (owner 2026-12-17): the type/country map of the typed fields, one source for server and admin.
F = {k: v for k, v in D['fields'].items() if k != 'note'}
assert F == {'taxi_traffic_permit': {'*': ['licenceNumber']}, 'vtc_register_certificate': {'*': ['licenceNumber']}, 'company_registration': {'SE': ['orgNumber', 'address'], 'FR': ['orgNumber', 'address', 'vat'], '*': ['orgNumber', 'address']}, 'tax_settings': {'SE': ['vat']}, 'vehicle_registration': {'*': ['plate']}}
for t, by in F.items():
    for country, fs in by.items():
        assert all(t in D['types'][f] for f in fs), (t, country)
SE, FRl = c['driverOnboarding']['settings']['defaults']['SE']['documents'], c['driverOnboarding']['settings']['defaults']['FR']['documents']
assert 'tax_settings' in SE['fleet'] and 'tax_settings' not in FRl['fleet'] + FRl['driver']
for k in ('X-Contract-Version', '>= since', 'approved without numbers (older panel)', 'still checked', 'not a security boundary'):
    assert k in D['versionGate'], k
for k in ('plate_required', 'plate_mismatch', 'NEVER overwritten', 'plate_missing', 'vehicle_not_found', 'does not show the stored plate'):
    assert k in D['plate'], k
for k in ('vat_required', 'invalid_vat_number', 'vat_org_mismatch', 'vat_number_required', 'vat_number_without_registration', 'ONLY through the seller-details writer', 'never prefilled', 'no version bump'):
    assert k in D['vat'], k
for k in ('address_required', 'fleet_address_required', 'field_not_for_type', 'one Fleet.version bump', 'nothing is written when one fails'):
    assert k in D['address'], k
assert 'plate_confirm_required' not in json.dumps(c) and 'confirm.plate' not in json.dumps(D)
types = c['driverOnboarding']['documents']['types']
for t in sum(D['types'].values(), []):
    assert t in types, t
for r in ('licence_number_required', 'invalid_licence_number', 'no_company'):
    assert r in D['licenceNumber'], r
for r in ('org_number_confirm_required', 'org_number_changed', 'CURRENT', 'org_number_missing'):
    assert r in D['confirm'], r
assert 'STAYS approved' in D['notConfirmedAgain'] and 'nothing is sent to the driver' in D['notConfirmedAgain'] and 'approved_before' in D['notConfirmedAgain'] and 'approved_before' in D['read']
assert 'ON DELETE CASCADE' in D['erase'] and 'licence_number_updated_at' in D['erase']
assert 'last 4 characters' in D['privacy'] and 'never in an error text or a log line' in D['privacy']
for k in ('licence_number_missing', 'org_number_not_confirmed', 'plate_not_confirmed', 'NO number', 'At most 500', 'stale tick', 'licence_number_missing only', 'filtered in SQL'):
    assert k in D['todo'], k
assert 'drivers.activate' in D['adminEdit'] and 'version_mismatch' in D['adminEdit'] and 'Rule 21' in D['adminEdit']
assert 'never to a member' in D['read'] and 'zone_out_of_scope' in D['read']
assert 'erased true' in D['erase'] and 'CLOSED' in D['decisionC'] and 'STAY approved' in D['decisionC'] and 'no data step' in D['decisionC']

spec = yaml.safe_load(open('openapi.yaml'))
S, Pa = spec['components']['schemas'], spec['paths']
assert spec['info']['version'] == c['version'], 'openapi version'
R = S['DocumentReviewCommand']
assert R['required'] == ['decision'], 'nothing new is required in the schema (the server decides per type)'
assert 'licenceNumber' in R['properties'] and R['properties']['licenceNumber']['maxLength'] == 100
assert set(R['properties']['confirm']['properties']) == {'orgNumber'} and R['properties']['confirm']['additionalProperties'] is False
assert R['properties']['plate']['maxLength'] == 20 and R['properties']['address']['maxLength'] == 200
assert R['properties']['vat']['required'] == ['registered'] and set(R['properties']['vat']['properties']) == {'registered', 'number'} and R['properties']['vat']['additionalProperties'] is False
assert 'licenceNumber' in S['Fleet']['properties'] and 'licenceNumber' not in S['Fleet'].get('required', [])
Ch = S['DocumentNumberCheck']
assert Ch['required'] == ['documentId', 'documentType', 'documentStatus', 'field', 'state']
assert Ch['properties']['state']['enum'] == ['confirmed', 'not_confirmed', 'approved_before', 'missing', 'recorded'] and Ch['properties']['field']['enum'] == ['licenceNumber', 'orgNumber', 'plate', 'vat', 'address']
T = S['DocumentNumberTodo']
assert T['properties']['kind']['enum'] == ['licence_number_missing', 'org_number_not_confirmed', 'plate_not_confirmed']
assert not any(k in T['properties'] for k in ('value', 'orgNumber', 'plate', 'licenceNumber')), 'no number in the to-do list'
assert S['DocumentNumberTodoPage']['required'] == ['items', 'total']
g = Pa['/admin/document-numbers']['get']
assert g['x-permission'] == 'drivers.read' and g['responses']['200']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/DocumentNumberChecks'}
assert {p['name'] for p in g['parameters'] if 'name' in p} == {'driverId', 'vehicleId'}
t = Pa['/admin/document-numbers/todo']['get']
assert t['x-permission'] == 'drivers.read' and {p['name'] for p in t['parameters'] if 'name' in p} == {'kind', 'country'}
pt = Pa['/admin/fleets/{fleetId}/licence-number']['patch']
assert pt['x-permission'] == 'drivers.activate' and {'$ref': '#/components/parameters/IdempotencyKey'} in pt['parameters'] and '409' in pt['responses']
cmd = S['FleetLicenceNumberCommand']
assert cmd['required'] == ['expectedVersion', 'licenceNumber', 'reason'] and (cmd['properties']['reason']['minLength'], cmd['properties']['reason']['maxLength']) == (3, 300)
assert S['FleetLicenceNumber']['required'] == ['fleetId', 'licenceNumber', 'version']
assert 'documentNumbers' in Pa['/admin/documents/{documentId}/review']['post']['description'] and 'plate_mismatch' in Pa['/admin/documents/{documentId}/review']['post']['description'] and 'X-Contract-Version' in Pa['/admin/documents/{documentId}/review']['post']['description']

# Reference: the licence normalisation and the compare rule of the server.
import re
def norm(x):
    v = re.sub(r'\s+', ' ', x.strip()).upper()
    # The server's pattern ^[\p{L}\p{N}][\p{L}\p{N} -]{0,29}$ (u): letters / digits, then letters, digits, spaces, hyphens.
    return v if re.fullmatch(r'[^\W_](?:[^\W_]| |-){0,29}', v) else None
assert norm('  tt   123-4567 ') == 'TT 123-4567' and norm('evtc075220001') == 'EVTC075220001'
assert norm('#X') is None and norm('') is None and norm('A' * 31) is None
canon = lambda v: re.sub(r'[\s.-]+', '', v).upper()
assert canon('987 654 321') == canon('987654321') and canon('556611-2222') == canon('5566112222') and canon('tst001') == canon('TST 001')
assert canon('AB-123-CD') != canon('AB-123-CE')
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v') and '\nv0.18.226 (DOCUMENT-NUMBERS' in md + open('CHANGELOG.md', encoding='utf-8').read()  # v0.18.231 moved the note to CHANGELOG.md
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
