#!/usr/bin/env python3
"""v0.18.364 (job TEN OF TEN, owner 2027-01-01): waiting voucher codes and rider groups follow the admin's countries. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 364), c['version']
a = c['promotions']['vouchers']['secondApproval']
for w in ('v0.18.364', 'only to admins whose scope covers that country and to the admin who asked for it', 'reject follows the same scope as approve', 'Requests filed before follow it too'):
    assert w in a, w
g = c['riderGroups']['inUse']
for w in ('v0.18.364', "usedBy names only promotions of the admin's countries", 'stays locked (409 group_in_use)'):
    assert w in g, w
assert "only promotions of the admin's countries are in it" in c['promotions']['onePerRider']['groupHeldByPromotions']['read']
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.364 (' in md and 'contract.json#riderGroups.inUse' in md
print('v0.18.364 ok')
