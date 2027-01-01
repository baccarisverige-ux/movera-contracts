#!/usr/bin/env python3
"""v0.18.356 (job TEN OF TEN, owner 2027-01-01): a late payment message never undoes a newer state. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 356), c['version']
fee = c['stripeFees']['webhook']
for words in ('v0.18.356', 'a charge.refunded for a payment of which a refund failed before', 'a payment_intent.payment_failed for a payment being processed', "only after Stripe's present state is read", 'nothing changes and the server asks again later'):
    assert words in fee, words
ride = c['cardPayments']['cardRefundFailed']
for words in ('v0.18.356', 'a late success after a final failure, or a late failure after a success', "only after Stripe's present state is read", 'her choice stays hers', 'the server asks again later'):
    assert words in ride, words
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.356 (' in md and 'contract.json#stripeFees.webhook' in md
print('v0.18.356 ok')
