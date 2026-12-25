#!/usr/bin/env python3
"""v0.18.298 (M24, R14; the owner's order of 2026-12-25): a driver bonus INSIDE assign, radar group, cancel or reassign meets
the same maximum, per-trip count and second admin as the Driver bonus button; the action itself never waits
(bonusApproval in its answer). Only added, optional. X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 298), c['version']
p = c['adminApproval']['partB']
a = p['bonusInside']
assert 'partB.bonusInside' in p['actions']['driverBonus']
assert a.startswith('v0.18.298')
for r in ('assign', 'radar-group', 'cancel', 'reassign'):
    assert 'POST /admin/trips/{tripId}/' + r in a, r
for t in ('money.driver_bonus', 'never waits', 'without the bonus', 'bonusApproval', '409 conflict reason admin_update_required',
          'the driver who LOST the trip', 'sends no offer', 'within the maximum'):
    assert t in a, t
assert 'Priority chosen with a bonus that waits, waits with it.' in a
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = o['components']['schemas']
for r, n in (('assign', 'AdminAssignCommand'), ('radar-group', 'AdminRadarGroupCommand'), ('cancel', 'AdminCancelCommand'), ('reassign', 'AdminReassignCommand')):
    op = o['paths']['/admin/trips/{tripId}/' + r]['post']
    assert 'v0.18.298' in op['description'] and '202' not in op['responses'], r
    assert op['requestBody']['content']['application/json']['schema']['$ref'].endswith('/' + n)
    for f in ('driverBonus', 'approvalAware', 'secondFactor'):
        assert f in S[n]['properties'], (n, f)
        assert f not in S[n]['required'], (n, f)
for n in ('TripProjection', 'AdminRadarGroup'):
    assert S[n]['properties']['bonusApproval']['allOf'][0]['$ref'].endswith('/PendingApproval')
    assert 'bonusApproval' not in S[n]['required']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.298 (DRIVER BONUS INSIDE' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.298 driver bonus inside trip actions: ok')
