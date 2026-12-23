#!/usr/bin/env python3
"""v0.18.262 (L-INVOICE-HELD-FOREVER, L-7-DAYS, F22 as live on the server): the card job's late rules in words."""
import json, sys
c = json.load(open('contract.json', encoding='utf-8'))
v = tuple(int(x) for x in c['version'].split('.'))
assert v >= (0, 18, 262), c['version']
lc = c['cardPayments']['lateCharge']
for k in ('rule', 'heldLate', 'noHold', 'invoice', 'apps'):
    assert k in lc, k
t = json.dumps(lc, ensure_ascii=False)
for w in ('one hour', '7 days', 'never charged late', 'no card debt', 'one staff alert', 'receipt_not_ready', 'card_held_late', 'card_part_never_charged',
          'while Stripe is off', 'no new field', 'never says paid'):
    assert w.lower() in t.lower(), w
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v0.18.') and 'v0.18.262 (' in md + ch and len(md.split('\n')) <= 1500
print('v0.18.262 card job late rules in words: ok')
