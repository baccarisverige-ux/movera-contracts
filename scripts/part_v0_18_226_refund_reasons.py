# v0.18.226 part (payment builder P1, step 5: owner Q8): refund by reason + disputes (contract.json#finish.refund.reasons).
# Run by scripts/verify_v0_18_226.py from the repository root; fails on any missing key.
import json, os, yaml
assert os.path.isfile('contract.json') and os.path.isfile('openapi.yaml'), 'run from the contracts repository root'
c = json.load(open('contract.json'))
spec = yaml.safe_load(open('openapi.yaml'))
S, Pa = spec['components']['schemas'], spec['paths']
R = c['finish']['refund']['reasons']
assert R['codes'] == ['driver_fault', 'movera_fault', 'goodwill']
for k in ('note', 'rule', 'late', 'noShareLeft', 'oldPanel', 'approval', 'disputes', 'view', 'server'):
    assert isinstance(R[k], str) and R[k], k
assert 'decisions/session-2026-12-15-answers.md:75' in R['note'] and 'NEXT payout' in R['late'] and 'never reopened' in R['late']
assert '409 trip_disputed' in R['disputes'] and 'LOST' in R['disputes'] and 'INQUIRY' in R['disputes'] and 'at most once' in R['disputes'] and 'derived_from_fromDriver' in R['oldPanel']
for r in ('trip_disputed', 'reason_conflict'):
    for lang in ('en', 'sv', 'fr'):
        assert R['errorTexts'][r][lang], (r, lang)
for code in R['codes']:
    for lang in ('en', 'sv', 'fr'):
        assert R['adminTexts'][code][lang], (code, lang)
assert S['RefundReasonCode']['enum'] == R['codes']
assert 'reasonCode' in S['AdminRefundCommand']['properties'] and 'reasonCode' not in S['AdminRefundCommand'].get('required', [])
assert 'reasonCode' in S['Refund']['properties'] and 'driverShare' in S['Refund']['properties']
assert 'reasonCode' in S['Approval']['properties']
assert 'trip_disputed' in Pa['/admin/trips/{tripId}/refund']['post']['description']
assert 'never in the rider view' in R['driverView'].lower() or 'Never in the rider view' in R['driverView']
assert R['driverTexts'] == {'en': 'Rider refund (your part)', 'sv': 'Återbetalning till resenären (din del)', 'fr': 'Remboursement au passager (votre part)'}
assert 'driverRefundTaken' in S['TripProjection']['properties']
assert 'type correction' in R['driverWeek'] and 'never change' in R['driverWeek'] and 'stay inside Rides' in R['driverWeek']
print('v0.18.226 part refund_reasons ok')
