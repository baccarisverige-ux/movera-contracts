#!/usr/bin/env python3
"""v0.18.362 (job TEN OF TEN, owner 2027-01-01): the admin's refund of a fee's card payment may name its payment; without a
name it runs only when the fee was paid by one card payment. Additive and optional; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
y = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 362), c['version']
rule = c['stripeFees']['refund']
for words in ('only that payment goes back, never another one', '409 invalid_transition, reason no_stripe_payment', '409 version_mismatch, reason fee_payment_not_named', '409 version_mismatch, reason fee_payment_changed', 'exactly one card payment that was ever paid'):
    assert words in rule, words
assert 'refunded first' not in rule, 'no old sentence beside the rule'
assert 'fee_payment_not_named, fee_payment_changed (409 version_mismatch' in c['errors']['reason'] and 'version_mismatch' in c['errors']['codes']
approve = c['adminApproval']['approve']
assert 'another payment or another amount is never taken instead' in approve and 'refund_changed: payment, or refund_changed: amount' in approve
body = y['components']['schemas']['StripeRefundBody']
assert body['required'] == ['reason'] and set(body['properties']) == {'reason', 'secondFactor', 'approvalAware', 'paymentIntentId'}, 'one new optional field'
post = y['paths']['/admin/riders/{riderId}/fees/{tripId}/stripe-refund']['post']
assert rule in post['description'] and '409' in post['responses']
assert 'paymentIntentId' in y['components']['schemas']['StripeFeePayment']['required'], 'the list says it on every row'
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.362 (' in md and 'contract.json#stripeFees.refund' in md
print('v0.18.362 ok')
