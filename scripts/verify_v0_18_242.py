#!/usr/bin/env python3
# v0.18.242 (Fable 1): the driver's share of money that goes back to the rider, with a discount; when Movera's credit is reversed.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 242), 'version 0.18.242 or later'
R, M, C = c['finish']['refund'], c['moveraCredit'], c['cardPayments']
for w in ('÷ what the rider paid for the ride.', "the fare less Movera's discount and less an old fee collected with it", 'rounded once', 'all of it back = his whole share', 'Never more than he still has on the trip.'):
    assert w in R['driverShare'], w
for w in ('only when the DRIVER carries the money back for the whole ride', 'never on top of it', 'never reverses the credit', 'At most one reversal per trip'):
    assert w in c['textsBefore0_18_244']['moveraCredit.reversal'], w  # v0.18.244 replaced the rule
for o, k in ((R, 'existing'), (c['deepFix1'], 'refunds'), (C, 'disputes'), (C, 'disputeHold')):
    assert 'finish.refund.driverShare' in o[k] and '÷ fare)' not in o[k] and '÷ (fare' not in o[k], k
    assert o[k + 'Before0_18_242'].startswith('Replaced in v0.18.242'), k
assert M['reversalBefore0_18_242'].startswith('Replaced in v0.18.242')
# The rule as a reference (minor units, half rounds up): parts give the same as the whole.
def target(s, p, carried): return (2 * s * min(p, carried) + p) // (2 * p)
for s, p in ((8000, 8000), (7999, 9001), (24001, 24333)):
    assert target(s, p, p) == s and target(s, p, p + 500) == s, 'all of it back = his whole share'
    half = p // 2
    first = target(s, p, half)
    assert first + (target(s, p, p) - first) == s and 0 <= first <= s
assert target(24000, 30000, 3000) == 2400, 'the 24 kr example of cardPayments.disputes, no discount'
d = yaml.safe_load(open('openapi.yaml'))['paths']['/admin/trips/{tripId}/refund']['post']['description']
assert R['driverShare'] in d and M['reversal'] in d
md, ch = open('CONTRACT.md', encoding='utf-8').read(), open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.242 (REFUND SHARE' in md + ch
_k = '\nv0.18.235 (RUNNING RIDE'
assert _k in ch and _k not in md and 'note moved in v0.18.242' in md
print('v0.18.242 refund share: ok')
