#!/usr/bin/env python3
# v0.18.259 (MONEY, row J23b, owner decisions 185-188, leading session 2026-12-23 11:35): the cleaning fee claim on a finished ride. Only added.
import json, yaml
c = json.load(open('contract.json'))
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
api = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S, P = api['components']['schemas'], api['paths']
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 259)
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.259 (' in md + ch
cd = c['configDefaults']
assert cd['cleaningClaimsOn'] is False and cd['cleaningClaimsChargeOn'] is False and cd['cleaningClaimAskHours'] == 24
cc = c['cleaningClaims']
for k in ('note', 'setting', 'max', 'states', 'driver', 'admin', 'rider', 'noAnswer', 'money', 'photos', 'neverCharged', 'questions'):
    assert k in cc, k
assert c['pricing']['cleaningFeeMax']['maxMinor'] == {'SEK': 200000, 'EUR': 15000}
assert 'decision 188' in cc['money'] and 'ALL' in cc['money']
assert '7 days' in cc['noAnswer'] and 'never charged' in cc['noAnswer']
assert 'lawyer' in cc['neverCharged']
st = S['CleaningClaimState']['enum']
assert st == ['asked', 'refused', 'approved', 'paid', 'disagreed', 'no_answer', 'upheld']
f = S['PricingFees']['properties']['cleaningClaims']['properties']
assert f['on']['default'] is False and f['chargeOn']['default'] is False and f['askWithinHours']['default'] == 24
assert 'cleaningClaims' not in S['PricingFees']['required']
for o in ('claimId', 'tripId', 'state', 'amountAsked', 'words', 'photos', 'askedAt'):
    assert o in S['CleaningClaim']['required'], o
for o in ('amountApproved', 'answerBy', 'decidedAt', 'paidAt', 'canPay', 'canDisagree', 'riderWords', 'adminNote'):
    assert o in S['CleaningClaim']['properties'] and o not in S['CleaningClaim']['required'], o
want = {
    ('get', '/driver/trips/{tripId}/cleaning-claim'): ['driver'],
    ('post', '/driver/trips/{tripId}/cleaning-claim'): ['driver'],
    ('get', '/admin/cleaning-claims'): ['admin'],
    ('get', '/admin/cleaning-claims/{claimId}'): ['admin'],
    ('post', '/admin/cleaning-claims/{claimId}/approve'): ['admin'],
    ('post', '/admin/cleaning-claims/{claimId}/refuse'): ['admin'],
    ('get', '/rider/cleaning-claims'): ['rider'],
    ('post', '/rider/cleaning-claims/{claimId}/pay'): ['rider'],
    ('post', '/rider/cleaning-claims/{claimId}/disagree'): ['rider'],
}
for (m, p), a in want.items():
    assert P[p][m]['x-actor'] == a, (m, p)
assert P['/admin/cleaning-claims/{claimId}/approve']['post']['x-permission'] == 'finance.edit'
assert P['/admin/cleaning-claims/{claimId}/refuse']['post']['x-permission'] == 'finance.edit'
assert P['/admin/cleaning-claims']['get']['x-permission'] == 'finance.read'
assert 'multipart/form-data' in P['/driver/trips/{tripId}/cleaning-claim']['post']['requestBody']['content']
assert '402' in P['/rider/cleaning-claims/{claimId}/pay']['post']['responses']
for r in ('cleaning_claims_off', 'cleaning_claim_too_late', 'cleaning_claim_exists', 'trip_not_finished', 'cleaning_claim_over_max',
          'cleaning_claim_photo_bad', 'cleaning_claim_photo_required', 'cleaning_claim_settled', 'cleaning_claim_not_found',
          'cleaning_charging_off', 'cleaning_no_card'):
    assert r in json.dumps(cc), r
B = c['textsBefore0_18_259']
assert c['pricing']['notInFormula'].startswith(B['pricing.notInFormula']) and 'contract.json#cleaningClaims' in c['pricing']['notInFormula']
print('v0.18.259 cleaning fee claim: ok')
# E's rider page (session A 12:23): the ride's end and the driver's first name, rider view only.
for o in ('rideEndedAt', 'driverFirstName'):
    assert o in S['CleaningClaim']['properties'] and o not in S['CleaningClaim']['required'], o
assert S['CleaningClaim']['properties']['rideEndedAt']['allOf'][0]['$ref'].endswith('/Timestamp')
assert 'rider view only' in S['CleaningClaim']['properties']['driverFirstName']['description']
assert 'payRefusalWords' in cc['questions']
print('v0.18.259 rider page fields: ok')
