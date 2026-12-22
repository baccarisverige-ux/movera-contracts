#!/usr/bin/env python3
# v0.18.238 (job 4, owner 2026-12-21 / 2026-12-22): a credit note for every refund.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 238), 'version 0.18.238 or later'
L = {'sv', 'fr', 'en'}
IV = c['sellerDetails']['invoice']
N = IV['creditNotes']
for w in ('EVERY refund', 'done BEFORE the invoice', 'refundedBeforeMinor is not sent any more', 'wait for each other', 'never more than the rider paid', 'never back-dated', 'oldest refund first'):
    assert w in N, w
assert IV['creditNotesBefore'].startswith('Replaced in v0.18.238') and '-> no credit note; the invoice shows refundedBefore' in IV['creditNotesBefore'], 'old rule kept (Rule 21)'
assert 'admin only for now' not in IV['pdf']['routes'] and 'GET /trips/{tripId}/credit-notes/{creditNoteId}.pdf (v0.18.238' in IV['pdf']['routes']
R = c['finish']['receipt']
assert 'Reading the receipt never makes an invoice' in R['fields238'] and 'rider view only' in R['fields238']
assert R['fields230'].startswith('v0.18.230 B4') and R['fields226'].startswith('v0.18.226 P1b')
T = c['sellerDetails']['texts']['invoice']
for k in ('downloadCreditNote', 'refundLine'):
    assert set(T[k]) == L, k
assert all('{amount}' in v and '{date}' in v for v in T['refundLine'].values())
spec = yaml.safe_load(open('openapi.yaml'))
S, P = spec['components']['schemas'], spec['paths']
assert 'creditNotes' in S['Receipt']['properties'] and 'creditNotes' not in S['Receipt']['required']
assert S['ReceiptCreditNote']['required'] == ['creditNoteId', 'number', 'refundId', 'amount', 'refundedAt', 'issuedAt']
assert 'refundedAt' in S['CreditNote']['properties'] and 'refundedAt' not in S['CreditNote']['required']
assert 'refundedBeforeMinor' in S['RideInvoice']['properties'], 'never removed in one release'
o = P['/trips/{tripId}/credit-notes/{creditNoteId}.pdf']['get']
assert o['x-actor'] == ['rider'] and 'application/pdf' in o['responses']['200']['content'] and '404' in o['responses']
assert P['/admin/trips/{tripId}/credit-notes/{creditNoteId}.pdf']['get']['x-permission'] == 'trips.read'
md, ch = open('CONTRACT.md', encoding='utf-8').read(), open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500
assert '\nv0.18.238 (CREDIT NOTE FOR EVERY REFUND' in md + ch
_k = '\nv0.18.231 (SUPPORT CHAT'
assert _k in ch and _k not in md and 'note moved in v0.18.238' in md
print('v0.18.238 credit note for every refund: ok')
