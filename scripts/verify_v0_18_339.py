#!/usr/bin/env python3
# v0.18.339 (2026-12-28, the number the boss session of account 2 gave; the release session may renumber): the bank's
# own checks, before under the working name verify_bank_Before0_18_NEXT.py. verify.sh runs this file. It also runs the
# checks of the app language text (scripts/verify_app_language.py), which the same number holds.
"""v0.18.332: money above 0 leaves only while the bank of the one who is paid is approved, in every zone; staff approve the
statement and the typed details together, in two steps (contract.json#driverBankDetails.approvedBank, .review). The number
also holds v0.18.321 and v0.18.301. Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 332), c['version']
d = c['driverBankDetails']
a, r = d['approvedBank'], d['review']
assert a['since'] == r['since'] == d['since'] == '0.18.332'
for t in ('Every zone, no exception', 'A clear statement alone opens nothing', 'the approval AND the pause over', 'never lost'):
    assert t in a['rule'], t
assert "the company's owner" in a['whoIsPaid']
for t in ('409 conflict, reason bank_not_approved', 'Nothing is written', 'confirmBankHold does not pass it', "company owner's"):
    assert t in a['markPaidByHand'], t
for t in ('no new claim', 'no release of a held share', 'only looked up at Stripe', 'at the moment of its release'):
    assert t in a['cardJob'], t
assert 'FOR UPDATE' in a['race'] and 'is not called back' in a['race'] and '0 or less' in a['open'] and 'nextPayoutAt is null' in a['payoutDay'] and 'also in a typed zone' in a['payoutDay'] and 'v0.18.332' in c['bankPayouts']['payoutDay']
assert 'only the weeks that will be paid to this driver' in r['waitingPayouts'] and 'leaves out payee.kind company' in r['waitingPayouts'] and 'only a statement: state none' in r['list']
assert 'as the last entry of Driver.requiredDocuments' in r['statementFile'] and 'not needed for the activation' in r['statementFile']
assert 'The way back' in c['driverBankDetails']['companyDriver'] and "the driver's own weeks only" in c['driverBankDetails']['approvedBank']['whoIsPaid']
assert 'It does not expire (the owner, 29 October 2026' in r['statementFile'] and 'stored as expired counts as approved, so as clear' in r['statementFile']
assert 'no new statement is asked for' in r['statementFile'] and 'another documentId or a higher version' in r['statementFile']
for t in ('none =', 'statement_missing =', 'in_review =', 'refused =', 'approved =', 'in the same transaction'):
    assert t in r['state'], t
for t in ('bank_not_uploaded', 'bank_details_missing', 'bank_statement_not_clear', 'bank_changed', 'bank_already_decided', 'row lock'):
    assert t in r['step2'], t
assert 'counts as clear' in r['step1'] and 'no reviewNote' in r['driverView'] and 'bank_details.view' in r['window'] and 'no-store' in r['window']
assert 'running week is not in it' in r['waitingPayouts']
assert "because the driver's own bank is not approved" in c['bankPayouts']['waitingSum'] and "paid to a company does not wait for the driver's bank" in c['bankPayouts']['waitingSum']
N = r['noticeTexts']
for k, body in (('bank_approved', ('Godkänt', 'Approuvé', 'Approved')), ('bank_refused', ('Avslaget', 'Refusé', 'Rejected'))):
    assert N[k] == {'title': {'sv': 'Min bank', 'fr': 'Ma banque', 'en': 'My bank'}, 'body': dict(zip(('sv', 'fr', 'en'), body))}, k
assert 'only write approve it or refuse it' in N['status']
g = {k['kind']: k for k in json.load(open('fixtures/notice_groups.json', encoding='utf-8'))['kinds']}
for k in ('bank_approved', 'bank_refused'):
    assert g[k]['group'] == 'money' and g[k]['important'] is True, k
y = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S, P = y['components']['schemas'], y['paths']
states = ['none', 'statement_missing', 'in_review', 'refused', 'approved']
for n in ('DriverBankDetails', 'DriverBankDetailsAdmin', 'BankDetailsReveal', 'AdminBankReview', 'BankReviewWindow'):
    assert S[n]['properties']['state']['enum'] == states, n
assert S['DriverBankDetails']['properties']['status']['enum'] == ['none', 'saved'] and S['DriverBankDetails']['required'] == ['status']
assert S['DriverBankDetails']['properties']['waitingPayouts']['items'] == {'$ref': '#/components/schemas/Money'}
assert S['DocumentStatus']['enum'] == ['missing', 'in_review', 'approved', 'rejected', 'expired'], 'Document.status keeps its values'
for n in ('Driver', 'Payout', 'Document'):
    assert S[n]['properties']['bankReview']['allOf'] == [{'$ref': '#/components/schemas/AdminBankReview'}] and 'bankReview' not in S[n].get('required', []), n
assert S['AdminBankReview']['properties']['statement']['enum'] == ['none', 'in_review', 'clear', 'rejected', 'approved']
q = S['AdminBankReviewCommand']
assert {'documentId', 'documentVersion', 'bankId'} <= set(q['properties']) and q['required'] == ['decision']
assert set(S['DocumentReviewCommand']['properties']['decision']['enum']) == {'approved', 'rejected', 'clear'}
for path, op in (('/admin/drivers/{driverId}/bank-details/review', 'adminGetBankReview'), ('/admin/bank-reviews', 'adminListBankReviews')):
    assert P[path]['get']['operationId'] == op and P[path]['get']['x-permission'] == 'documents.approve', path
item = S['BankReviewPage']['properties']['items']['items']['properties']
assert set(item) == {'driverId', 'name', 'country', 'state', 'statement', 'waitingSince', 'last4'}, 'never a full number in the list'
assert S['BankReviewPage']['properties']['counts']['required'] == ['waiting', 'approved', 'notApproved', 'rejected', 'all']
assert 'bank_not_approved' in P['/admin/payouts/{payoutId}/paid']['post']['description']
m = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.332 (' in m and 'bank_not_approved' in m and 'driverBankDetails.review' in m
print('v0.18.332 money leaves only while the whole bank is approved: ok')
assert c['version'].split('.')[:2] == ['0', '18'] and len(c['version'].split('.')) == 3  # three parts: servers and apps read three
import runpy; runpy.run_path('scripts/verify_app_language.py')
