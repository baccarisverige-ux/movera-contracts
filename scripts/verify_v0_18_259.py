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
# H2's nine additions (session A 12:30, leading 12:41).
txt = json.dumps(cc, ensure_ascii=False)
assert 'min(amountAsked, maxAmount)' in cc['admin']                                   # a
assert 'from asked, disagreed or no_answer' in cc['admin']                            # b
assert 'upheld' in cc['rider'] and 'once per claim' in cc['rider'] and 'before answerBy' in cc['rider']  # c
assert "from the trip's end (completedAt)" in cc['driver'] and 'any status other than completed' in cc['driver']  # d
assert 'JPEG, PNG or HEIC' in cc['photos'] and '10 MB' in cc['photos'] and 'WebP' not in cc['photos']  # e
for a in ('driver', 'admin', 'rider'):                                               # f
    g = P['/' + a + '/cleaning-claims/{claimId}/photos/{photoId}']['get']
    assert g['x-actor'] == [a] and set(g['responses']['200']['content']) == {'image/jpeg', 'image/png', 'image/heic'}
assert 'expiresAt' not in S['CleaningClaimPhoto']['properties'] and '/api/v1/' in cc['photos']
for (m, p) in [('post', '/driver/trips/{tripId}/cleaning-claim'), ('post', '/admin/cleaning-claims/{claimId}/approve'),
               ('post', '/admin/cleaning-claims/{claimId}/refuse'), ('post', '/rider/cleaning-claims/{claimId}/pay'),
               ('post', '/rider/cleaning-claims/{claimId}/disagree')]:                # g
    assert any(x.get('$ref', '').endswith('/IdempotencyKey') for x in P[p][m]['parameters']), p
assert 'cleaning_fee' in S['EarningsEntryKind']['enum'] and 'no refund of a paid claim in 0.18.259' in cc['money']  # h
assert 'no push and no notice in 0.18.259' in cc['rider'] and 'approvedNotice' in cc['questions']  # i
print('v0.18.259 H2 additions: ok')
# B's admin additions (session A 13:18).
for o in ('maxAmount', 'zoneId', 'driverId'):
    assert o in S['CleaningClaim']['properties'] and o not in S['CleaningClaim']['required'], o
    assert 'admin view' in S['CleaningClaim']['properties'][o].get('description', '').lower(), o
assert 'maxAmount, zoneId and driverId' in cc['admin']
print('v0.18.259 B admin fields: ok')
# E's rider points (session A 13:20).
assert 'origin-relative' in cc['photos'] and 'TripProjection.driver.photoUrl' in cc['photos'] and 'Bearer' in cc['photos']
assert 'GET /rider/cards/intents/{paymentIntentId}' in cc['rider'] and 'paymentIntentId:<pi_...>' in cc['rider'] and 'never the client secret' in cc['rider']
print('v0.18.259 E rider points: ok')
# E's list shape (session A 13:24).
assert 'GET /rider/cleaning-claims?cursor=&limit= -> CleaningClaimList { items (newest first), nextCursor? }' in cc['rider']
assert {x['name'] for x in P['/rider/cleaning-claims']['get']['parameters'] if 'name' in x} >= {'cursor', 'limit'}
assert P['/rider/cleaning-claims']['get']['responses']['200']['content']['application/json']['schema']['$ref'].endswith('/CleaningClaimList')
print('v0.18.259 rider list shape: ok')
# H2's payoutLine proposal written next to the open question (session A 13:41).
assert "H2's proposal" in cc['questions']['payoutLine'] and 'after movera_credit' in cc['questions']['payoutLine']
if tuple(map(int, c['version'].split('.'))) < (0, 18, 260):  # answered in v0.18.260 (owner Q77): verify_v0_18_260 checks the code is there
    assert 'cleaning_fee' not in S['PayoutLine']['properties']['code']['enum'], 'only a proposal: no new code yet'
print('v0.18.259 payoutLine proposal: ok')
# Leading 13:44, owner decision 182: the hold amount is no longer shown before a normal booking (cardPayments.holdShown, Rule 21).
hs = c['cardPayments']['holdShown']
assert hs.startswith(B['cardPayments.holdShown']), 'Rule 21'
new = hs[len(B['cardPayments.holdShown']):]
assert 'decision 182' in new and 'not shown' in new and 'does not send cardHoldShown' in new and 'cardHoldShown 0' in new and 'nothing more to pay' in new
print('v0.18.259 hold not shown before booking: ok')
