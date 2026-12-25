#!/usr/bin/env python3
"""v0.18.290 (W1-15, 2026-12-25): the cancellation rate is counted on every ride the driver confirmed. Only added text, one
optional field and proposed words."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 290), c['version']
p = c['driverHome']['performance']
old, new = p['note'].split(' v0.18.290 ', 1)
assert old.endswith('(rating 4.7, acceptance 85 %, cancels 5 %).'), 'the old text stays, text added'
for t in ('every ride the driver confirmed in the window, however he got it', 'tripsCancelled / ridesConfirmed', 'null while ridesConfirmed < minTrips', 'from one place'):
    assert t in new, t
assert (p['windowDays'], p['minOffers'], p['minTrips']) == (30, 10, 10), 'the window and the minimums stay'
w = p['cancelRateWords']
assert w['status'] == 'proposal, words shown to the owner before release'
assert all('{days}' in w[l] and '100' not in w[l] for l in ('en', 'sv', 'fr'))
s = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))['components']['schemas']['DriverPerformance']
assert s['properties']['ridesConfirmed']['type'] == 'integer' and 'ridesConfirmed' not in s['required'], 'optional'
assert 'ridesConfirmed < 10' in s['properties']['cancellationPct']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.290 (CANCELLATION RATE BASE' in notes and notes.count('v0.18.286 (BOOKED START ON EVERY DOOR') == 1
print('v0.18.290 cancellation rate base: ok')
