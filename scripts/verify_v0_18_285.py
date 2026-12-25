#!/usr/bin/env python3
"""v0.18.285 (job W1-1, 2026-12-25): the ride check carries the reason, the follow-up answers and the person's own words
(safety.rideCheck.details); a silent case for silentCaseReasons; Incident.rideCheck.answer reported. Only added."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 285), c['version']
r = c['safety']['rideCheck']
assert r['answers'] == ['ok', 'need_help'], 'the wire answers stay'
assert r['incidentAnswers'][:3] == ['need_help', 'no_answer', 'reported']
assert r['silentCaseReasons'][:4] == ['wrong_place', 'asked_to_leave', 'car_broke_down', 'something_else']
assert set(r['silentCaseNeedsNote']) <= set(r['silentCaseReasons']) and 'something_else' in r['silentCaseNeedsNote']
d = r['details']
R, D = d['reasonCodes']['rider'], d['reasonCodes']['driver']
assert R[:9] == ['accident', 'someone_hurt', 'feel_unsafe', 'wrong_place', 'asked_to_leave', 'car_broke_down', 'asked_to_stop', 'asked_for_route', 'something_else']
assert D[:11] == ['accident', 'someone_hurt', 'feel_unsafe', 'car_problem', 'rider_asked_stop', 'traffic', 'rider_stop_here', 'rider_changed_destination', 'road_closed', 'rider_other_route', 'something_else']
assert d['limits'] == {'reasonCode': 40, 'answers': 6, 'id': 40, 'note': 280}
assert all(len(x) <= 40 and x == x.lower() for x in R + D + r['silentCaseReasons'])
assert set(r['silentCaseReasons']) <= set(R) | set(D)
for t in ('never in a log', 'incidents.read', 'account is erased'):
    assert t in d['privacy'], t
assert 'older server ignores details' in d['bothOrdersSafe'] and 'only gains detailsStored' in d['bothOrdersSafe']
assert 'never refused' in d['unknownReason'] and 'never lost' in d['neverRefused']
for t in ('alarm false', 'Once per check', 'ONE ride_check incident', 'need_help after it'):
    assert t in r['silentCase'], t
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = o['components']['schemas']
rep = S['RideCheckReport']
assert rep['properties']['details']['allOf'] == [{'$ref': '#/components/schemas/RideCheckDetails'}]
assert rep['required'] == ['checkId', 'trigger', 'at'], 'details stays optional'
det = S['RideCheckDetails']
assert det['required'] == ['reasonCode'] and list(det['properties']) == ['reasonCode', 'answers', 'note']
assert 'enum' not in det['properties']['reasonCode'], 'an unknown code is not refused'
assert det['properties']['answers']['maxItems'] == 6 and det['properties']['note']['maxLength'] == 280
for n in ('IncidentRideCheck', 'RideCheckRow'):
    assert {'reasonCode', 'answers', 'note'} <= set(S[n]['properties']) and not {'reasonCode', 'answers', 'note'} & set(S[n]['required']), n
assert 'reported' in S['IncidentRideCheck']['properties']['answer']['enum']
rr = S['RideCheckReceipt']
assert not {'reasonCode', 'answers', 'note', 'details'} & set(rr['properties']), 'the receipt never carries the words back'
assert rr['properties']['detailsStored']['type'] == 'boolean' and 'detailsStored' not in rr['required']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.285 (RIDE CHECK: THE REASON AND THE ANSWERS' in notes
print('v0.18.285 ride check: the reason and the answers: ok')
