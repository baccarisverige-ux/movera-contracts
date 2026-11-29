#!/usr/bin/env python3
"""v0.18.182 (PIN per zone + the rider's own PIN; owner 2026-11-28): contract.json#pinPerZone, openapi
RiderAppConfig.features.pin description, Rider.safety / RiderProfileUpdate.safety { pinAlways }, TripProjection.pinSource,
fixtures/pin_per_zone.json follows the rule, the CONTRACT.md note and the v0.18.171 and v0.18.170 notes moved word for word to
CHANGELOG.md (Rule 21 / Rule 25). Run by scripts/verify.sh (Rule 25)."""
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 182), 'version 0.18.182 or later'
g = c['pinPerZone']
assert g['since'] == '0.18.182', 'since'
for k in ('note', 'riderConfigFeature', 'riderChoice', 'bookingRule', 'pinSource', 'rider', 'driver', 'admin', 'oldApps'):
    assert isinstance(g[k], str) and g[k], k
assert g['sources'] == ['zone', 'rider', 'both'], 'sources'
assert 'OR rider.safety.pinAlways' in g['bookingRule'] and 'never changes a booked trip' in g['bookingRule'], 'booking rule'
for k in ('riderSwitch', 'riderSwitchHelp', 'riderAreaNote', 'driverTypeCodeFirst', 'driverPinRequiredChip', 'adminRiderLine', 'adminTripWhy', 'adminOldSwitch'):
    for lang in ('sv', 'fr', 'en'):
        assert g['texts'][k][lang], k + ' ' + lang
assert g['texts']['riderSwitch']['sv'] == 'PIN på alla mina resor', 'owner-OK rider switch text'
assert g['texts']['driverTypeCodeFirst']['sv'] == 'Skriv resenärens kod först', 'driver hint kept (Rule 21)'
assert g['texts']['driverPinRequiredChip'] == {'sv': 'PIN krävs', 'fr': 'Code PIN requis', 'en': 'PIN required'}, 'driver chip'
assert 'Start slide stays enabled' in g['driver'] and 'chime' in g['driver'], 'driver flow (PR #718)'
assert not any('WAITS FOR OWNER' in str(v) for v in g['texts'].values()), 'owner approved'
spec = yaml.safe_load(open('openapi.yaml'))
sch = spec['components']['schemas']
assert sch['RiderAppConfig']['properties']['features']['properties']['pin']['type'] == 'boolean', 'features.pin stays a boolean'
assert 'pickupPin.required' in sch['RiderAppConfig']['properties']['features']['properties']['pin']['description'], 'features.pin source'
assert sch['Rider']['properties']['safety'] == {'$ref': '#/components/schemas/RiderSafety'}, 'Rider.safety'
# v0.18.185 (shareTripV3.preferences) adds tripShare and tripShareAuto; pinAlways stays required.
assert sch['RiderSafety']['required'][0] == 'pinAlways' and sch['RiderSafety']['additionalProperties'] is False, 'RiderSafety'
assert sch['RiderProfileUpdate']['properties']['safety'] == {'$ref': '#/components/schemas/RiderSafetyUpdate'}, 'update safety'
assert 'safety' not in sch['RiderProfileUpdate'].get('required', []), 'safety optional'
assert sch['TripProjection']['properties']['pinSource']['enum'] == g['sources'], 'pinSource'
assert 'pinSource' not in sch['TripProjection'].get('required', []), 'pinSource optional'
f = json.load(open('fixtures/pin_per_zone.json'))
assert f['since'] == '0.18.182' and len(f['cases']) >= 7
for case in f['cases']:
    zone = case['zoneOwn'] if case['zoneOwn'] is not None else (case['standard'] if case['standard'] is not None else False)
    assert case['featuresPin'] == zone, case['name'] + ': features.pin = the zone'
    req = zone or case['pinAlways']
    assert case['pinRequired'] == req, case['name'] + ': pinRequired = zone OR rider'
    src = ('both' if zone and case['pinAlways'] else 'zone' if zone else 'rider') if req else None
    assert case['pinSource'] == src, case['name'] + ': pinSource'
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
assert "\nv0.18.182 (PIN per zone + the rider's own PIN;" in md + ch and '`contract.json#pinPerZone`' in md, 'notes'
assert all('\n' + v + ' (' not in md and '\n' + v + ' (' in ch for v in ('v0.18.169', 'v0.18.170', 'v0.18.171')), 'v0.18.169-171 notes moved'
assert md.count('\n') <= 1500, 'CONTRACT.md at most 1500 lines'
print('v0.18.182 pinPerZone ok')
