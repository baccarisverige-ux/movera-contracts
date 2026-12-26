#!/usr/bin/env python3
"""v0.18.291 (2026-12-25): Payout.breakdown leaves Movera's part of a cash fare out of rides and cashReceived. Only text."""
import json, os, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 291), c['version']
b = c['driverPayoutDetails']['breakdown']
old, new = b.split(' v0.18.291 ', 1)
assert old.endswith('(priceDisplay.payoutSummary; 0 without a summary).'), 'the old text stays, text added'
for t in ('less the payout\'s Movera credits', 'rides is without them', 'stays in rides', 'do not change', 'rides 160, cashReceived 140, amount 20'):
    assert t in new, t
fare, credit, taken, earnings = 200, 60, 140, 160
assert taken == fare - credit and earnings - taken == earnings + credit - fare == 20, 'the example holds the sum rule'
p = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))['components']['schemas']['PayoutBreakdown']['properties']
assert 'v0.18.291: without the Movera credits' in p['rides']['description'] and 'v0.18.291: less the Movera credits' in p['cashReceived']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.291 (PAYOUT BREAKDOWN WITH MOVERA CREDIT' in notes and notes.count('v0.18.286 (BOOKED START ON EVERY DOOR') == int(os.path.exists('scripts/verify_v0_18_286.py'))
print('v0.18.291 payout breakdown with Movera credit: ok')
