#!/usr/bin/env python3
# v0.18.226 P1b (fix-plan step 10; owner 2026-12-16: the seller of a ride is the driver's fleet): contract.json#sellerDetails,
# Fleet.vatNumber / vatRegistered, the address and VAT answer needed for a new approval (recorded by the admin from the
# company's documents, step 2G), the admin's company-details write and history (openapi part 2345). Fails before v0.18.226.
# The reference rules below are the ones the server and the apps follow; contract.json#sellerDetails.examples agree.
import json, re, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 226), 'version 0.18.226 or later'
SD = c['sellerDetails']
assert SD['since'] == '0.18.226'
for k in ('note', 'who', 'fields', 'normalise', 'country', 'vatAnswer', 'vatFrom', 'adminWrite', 'approval', 'vatUnknown',
          'adminList', 'history', 'audit', 'privacy', 'erase'):
    assert isinstance(SD[k], str) and SD[k], k
assert "THE SELLER OF A RIDE IS THE DRIVER'S FLEET (COMPANY)" in SD['note']
assert set(SD['validation']) == {'SE', 'FR', 'other'} and set(SD['apps']) == {'driver', 'admin', 'server', 'rider'}
# Step 2G (owner 2026-12-17): Movera records the company details from the company's documents; the fleet owner reads them
# only: no owner write, no VAT number at sign-up / start-company, no reminder to the owner (all never released).
for gone in ('ownerWrite', 'startCompany', 'reminder', 'vatReminder'):
    assert gone not in SD, gone
assert '/driver/fleet/seller-details' not in json.dumps(c) and 'FleetSellerCommand' not in json.dumps(c)
assert 'read-only' in SD['apps']['driver'] and 'askMovera' in SD['apps']['driver']
assert SD['texts']['askMovera']['sv'] == 'Kontakta Movera för att ändra företagsuppgifterna.'
assert 'fleet_address_missing' in SD['approval'] and 'ALREADY approved' in SD['approval'] and 'never blocked' in SD['approval']
assert 'drivers.viewSensitive' in SD['history'] and 'last 4' in SD['audit'] and 'never' in SD['privacy']
for gone in ('agent', 'Movera acts as AGENT', 'seller_is_fleet', '/driver/seller-details'):
    assert gone not in json.dumps(SD), gone
REASONS = ['invalid_vat_number', 'vat_org_mismatch', 'vat_number_required', 'vat_number_without_registration', 'invalid_vat_from_date', 'fleet_address_required', 'fleet_address_missing', 'fleet_vat_missing',
           'reason_required', 'version_mismatch']
assert SD['reasons'] == REASONS, SD['reasons']
for r in REASONS:
    t = SD['texts']['reasons'][r]
    assert set(t) == {'sv', 'fr', 'en'} and all(t.values()), r
assert not {'addressMissing', 'save', 'saved', 'vatUnknown', 'fromDocuments'} & set(SD['texts']) and not {'fleet_address_set', 'not_fleet_owner'} & set(SD['texts']['reasons'])
for k in ('title', 'whyNeeded', 'address', 'vatRegistered', 'yes', 'no', 'vatNumber', 'fromFleet', 'askMovera', 'vatRegisteredFrom'):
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

# Reminder; the legal company is untouched (owner 2026-12-16: no Movera company block).
RM = c['driverOnboarding']['reminders']
assert 'fleet_address_missing' not in RM['kinds'] and 'fleet_address_missing' not in RM['texts'] and 'fleet_seller_details' not in RM['fixTargets'] and 'fleet_seller_details' not in RM['texts']['actions']
assert 'vatNumber' not in c['legal']['company'] and 'seller_details_missing' not in RM['kinds']
# Step 2G (owner 2026-12-17 "Already company send document prove vat and adress"): the admin records address and VAT
# answer from the company's documents; a NEW approval needs both; no VAT reminder to the owner (never released).
assert 'fleet_vat_unknown' not in RM['kinds'] and 'fleet_vat_unknown' not in RM['texts'] and 'vatReminder' not in SD and 'vatUnknown' not in SD['texts']
assert 'fleet_vat_missing' in SD['approval'] and "company's documents" in SD['approval'] and 'never blocked' in SD['approval']
assert 'fleet_vat_missing' in SD['reasons'] and SD['texts']['reasons']['fleet_vat_missing']['sv'] == 'Momssvaret saknas. Företaget kan inte godkännas.'
assert 'vatUnknown=true' in SD['adminList'] and 'Fleet.vatUnknown' in SD['vatUnknown'] and 'reminder' not in SD['vatUnknown']

spec = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S, Pa = spec['components']['schemas'], spec['paths']
assert spec['info']['version'] == c['version']
assert 'vatNumber' not in S['LegalCompany']['properties']
assert 'vatNumber' in S['Fleet']['properties'] and 'vatNumber' not in S['Fleet'].get('required', [])
assert 'vatNumber' not in S['FleetCompany']['properties'] and 'FleetSellerCommand' not in S
assert 'vatRegistered' in S['Fleet']['properties'] and 'vatRegistered' not in S['Fleet']['required'] and S['Fleet']['properties']['vatRegisteredFrom']['format'] == 'date'
assert 'vatRegisteredFrom' in S['AdminFleetSellerCommand']['properties']
assert 'An ADMIN may send vatRegisteredFrom' in SD['vatFrom'] and 'OWNER' not in SD['vatFrom'] and 'no other member' in SD['erase']
assert S['Fleet']['properties']['approvalBlockedReason']['enum'] == ['fleet_has_no_car'] and 'addressMissing' in S['Fleet']['properties'] and 'addressMissing' not in S['Fleet']['required']
assert S['AdminFleetSellerCommand']['required'] == ['expectedVersion', 'reason']
assert S['SellerDetailsHistory']['required'] == ['items']
want = {
    ('/admin/fleets/{fleetId}/seller-details', 'put'): (['admin'], 'drivers.activate'),
    ('/admin/fleets/{fleetId}/seller-details/history', 'get'): (['admin'], 'drivers.viewSensitive'),
}
for (p, m), (actors, perm) in want.items():
    o = Pa[p][m]
    assert o['x-actor'] == actors and o.get('x-permission') == perm, (p, m)
    if m == 'put': assert {'$ref': '#/components/parameters/IdempotencyKey'} in o['parameters'], (p, m)
for gone in ('/driver/seller-details', '/admin/drivers/{driverId}/seller-details', '/driver/fleet/seller-details'):
    assert gone not in Pa, gone
assert any(p.get('name') == 'addressMissing' for p in Pa['/admin/fleets']['get']['parameters'])
assert any(p.get('name') == 'vatUnknown' for p in Pa['/admin/fleets']['get']['parameters'])
assert 'vatUnknown' in S['Fleet']['properties'] and 'vatUnknown' not in S['Fleet']['required']
assert 'fleet_vat_unknown' not in S['DriverReminder']['properties']['kind']['enum']
assert 'fleet_address_missing' not in S['DriverReminder']['properties']['kind']['enum'] and 'fleet_seller_details' not in S['ReminderFix']['properties']['target']['enum']
t = open('CONTRACT.md', encoding='utf-8').read()
assert t.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.226 P1b (SELLER-DETAILS' in t + open('CHANGELOG.md', encoding='utf-8').read()  # v0.18.232 moved the note to CHANGELOG.md
assert t.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.226 seller details: ok')

# Step 2B: the invoice data, its settings and the receipt additions.
IV = SD['invoice']
for k in ('note', 'snapshot', 'seller', 'number', 'vat', 'lineTypesNote', 'promotion', 'creditNotes', 'routes', 'settings', 'export'):
    assert isinstance(IV[k], str) and IV[k], k
assert IV['reasons'] == ['no_invoice_for_trip', 'invoice_vat_rules_missing', 'invoice_seller_vat_unknown', 'invoice_seller_details_missing', 'country_unknown', 'reason_required', 'version_mismatch']
assert 'savepoint' in IV['snapshot'] and 'never add up to more' in IV['creditNotes'] and 'write order' in IV['vat']
assert 'tip' in IV['lineTypes'] and 'cancel' in IV['lineTypes'] and 'no_show' in IV['lineTypes'] and 'discount' not in IV['lineTypes'] and 'cancel_fee' not in IV['lineTypes']
assert 'without gaps' in IV['number'] and 'rounded half away from zero' in IV['vat'] and 'never rewritten' in IV['snapshot']
assert 'PICKUP HAPPENED' in IV['seller'] and 'paid 100 % by a Movera promotion keeps its invoice' in IV['seller'] and 'No invoice in the driver app' in IV['routes'] and 'UNSET' in IV['settings']
assert '/driver/trips/{tripId}/invoice' not in Pa
for k in ('title', 'download', 'creditNote', 'no_invoice_for_trip', 'invoice_vat_rules_missing', 'invoice_seller_vat_unknown', 'invoice_seller_details_missing'):
    assert set(SD['texts']['invoice'][k]) == {'sv', 'fr', 'en'}, k
assert 'fields226' in c['finish']['receipt']
RP = S['Receipt']['properties']
for f in ('startedAt', 'endedAt', 'durationSeconds', 'categoryLabel', 'vehicle', 'driver', 'payment', 'pickedUp', 'invoiceAvailable'):
    assert f in RP and f not in S['Receipt'].get('required', []), f
assert list(S['InvoiceSettings']['properties']['lineRules']['properties']) == IV['lineTypes']
assert S['RideInvoiceLine']['properties']['lineType']['enum'] == IV['lineTypes']
for p, m, perm in (('/trips/{tripId}/invoice', 'get', None), ('/admin/trips/{tripId}/invoice', 'get', 'trips.read'),
                   ('/admin/invoice-settings/{country}', 'get', 'settings.read'), ('/admin/invoice-settings/{country}', 'put', 'settings.publish')):
    assert Pa[p][m].get('x-permission') == perm, (p, m)
assert 'onBehalfOn' in S['InvoiceSettings']['required'] and 'default false' in IV['settings'] and 'OFF by default' in IV['settings']
# 2D: rating after a skip, Receipt.myRating, TripProjection.pickedUp (all optional; the rider view only).
R226 = c['finish']['receipt']['rating226']
assert {'from': 'skipped', 'to': 'submitted', 'rater': 'rider'}.items() <= c['ratingTransitions'][-1].items() and 'Old rider apps are unaffected' in R226
assert 'ONCE later' in R226 and 'submitted rating is final' in R226 and 'his skip is final' in R226
assert RP['myRating']['required'] == ['stars'] and 'myRating' not in S['Receipt'].get('required', [])
assert 'pickedUp' in S['TripProjection']['properties'] and 'pickedUp' not in S['TripProjection'].get('required', [])
# 2C: the PDF (groups cover every line type exactly once; texts in sv/fr/en; three PDF routes, JSON 409 reasons).
PDF = IV['pdf']
assert sorted(sum(PDF['groups'].values(), [])) == sorted(IV['lineTypes']) and 'never dropped' in PDF['groupsNote']
TP = SD['texts']['invoice']['pdf']
for k, v in TP.items():
    for vv in (v.values() if k == 'groups' else [v]):
        assert set(vv) == {'sv', 'fr', 'en'}, k
assert set(TP['groups']) == set(PDF['groups'])
for p, perm in (('/trips/{tripId}/invoice.pdf', None), ('/admin/trips/{tripId}/invoice.pdf', 'trips.read'), ('/admin/trips/{tripId}/credit-notes/{creditNoteId}.pdf', 'trips.read')):
    g = Pa[p]['get']
    assert g.get('x-permission') == perm and 'application/pdf' in g['responses']['200']['content'] and '409' in g['responses'], p
assert 'no number used' in IV['seller'] and 'NUMBER only' in PDF['headers'] and 'no-store' in PDF['headers']
# 2E: the driver's ended-trip places (two new keys, the same words; same rule as driverTripDetails.places.mask).
DP = c['finish']['receipt']['driverPlaces226']
assert 'places226' not in c['driverTripHistory'] and 'same rule as driverTripDetails.places.mask' in DP and '3 decimals' in DP
for _p, _m in (('/driver/trips', 'get'), ('/driver/trips/{tripId}/receipt', 'get')):
    assert DP in Pa[_p][_m]['description'], _p
assert DP in S['DriverTripHistoryItem']['description']
# Admin plan C: the read-only status route.
assert Pa['/admin/trips/{tripId}/invoice/status']['get'].get('x-permission') == 'trips.read' and S['InvoiceStatus']['required'] == ['exists', 'creditNotes', 'invoiceable']
assert 'creates no invoice, uses no number' in IV['status'] and 'not audited' in IV['status']
# Release 1 integration fix 2 (Fable order): the server copies the company's licence number into the snapshot.
_LN = 'present when the company has a licence number recorded, absent otherwise'
assert _LN in IV['snapshot'] and 'absent today' not in IV['snapshot']
_LD = S['RideInvoice']['properties']['seller']['properties']['licenceNumber']['description']
assert _LN in _LD.lower() and 'absent today' not in _LD.lower(), _LD
print('v0.18.226 invoice data: ok')
