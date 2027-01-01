#!/usr/bin/env python3
"""v0.18.362 (job TEN OF TEN, owner 2027-01-01): the admin calls of promotions follow the admin's countries, as vouchers. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 362), c['version']
p = c['promotions']
for w in ('v0.18.362', "follows the admin's countries exactly as vouchers do", 'single zones are not compared', '403 zone_out_of_scope', 'an edit never moves a promotion to a country', 'GET /admin/promotions and GET /admin/vouchers', 'GET /admin/promotions/cost leave the other countries out'):
    assert w in p['rolesNote'], w
assert "one of the admin's zones is in that country" in p['vouchers']['moneyRules']['scope']
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.362 (' in md and 'contract.json#promotions.rolesNote' in md
print('v0.18.362 ok')
