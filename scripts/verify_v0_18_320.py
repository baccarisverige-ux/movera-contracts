#!/usr/bin/env python3
"""v0.18.320: the approvals page: more on the list and the history, and one request's details (GET /admin/approvals/{approvalId}). Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 320), c['version']
p = c['adminApproval']['page']
assert p['since'] == '0.18.320' and p['details']['route'] == 'GET /admin/approvals/{approvalId}'
for t in ('the requests he may decide', 'his zones cover', 'he asked for himself', 'without approval.decide', 'only his own'):
    assert t in p['list']['who'], t
assert 'approvedWithOwnCode' in p['list']['ownCode'] and 'optional' in p['refusalReason']
for t in ('approve_permission' not in json.dumps(p), 'exactly who may decide' in p['details']['who'], 'approval_not_found' in p['details']['errors']):
    assert t
O = yaml.safe_load(open('openapi.yaml', encoding='utf-8')); P, S = O['paths'], O['components']['schemas']
A = S['Approval']
for k in ('requestedByName', 'decidedByName', 'reason', 'expiresAt', 'closedBy', 'approvedWithOwnCode', 'person', 'country', 'periodStart', 'periodEnd'):
    assert k in A['properties'] and k not in A['required'], k
assert A['properties']['closedBy']['enum'] == ['admin', 'changed']
assert A['properties']['person']['allOf'] == [{'$ref': '#/components/schemas/ApprovalPerson'}] and set(S['ApprovalPerson']['properties']) == {'type', 'id', 'firstName'}
assert 'trip adjust' in p['details']['person'] and 'decidedAt' in p['list']['refundedAt'] and 'never read from targetId' in p['list']['runPeriod'] and 'never worked out from periodEnd' in p['list']['runPeriod']
# A bonus given on a cancel or reassign is paid to the driver who lost the trip (partB.bonusInside): the request names him.
assert 'on a cancel or reassign: the driver who LOST the trip, whoever has it now' in p['details']['person'] and 'earlier requests' in p['details']['person']
assert set(P['/admin/approvals/{approvalId}']) == {'get'}
g = P['/admin/approvals/{approvalId}']['get']
assert g['x-actor'] == ['admin'] and 'requestBody' not in g and {'403', '404'} <= set(g['responses'])
assert g['responses']['200']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/ApprovalDetails'}
D = S['ApprovalDetails']
assert sorted(D['required']) == ['approval', 'earlier'] and set(D['properties']) == {'approval', 'person', 'ride', 'payer', 'payouts', 'earlier'}
assert D['properties']['payer']['enum'] == ['driver', 'movera']
assert not {'lat', 'lng', 'phone', 'email'} & set(S['ApprovalRide']['properties'])
assert sorted(S['ApprovalPayouts']['required']) == ['complete', 'items', 'total']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.320 (THE APPROVALS PAGE' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.320 the approvals page: ok')
