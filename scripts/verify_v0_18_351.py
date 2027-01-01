#!/usr/bin/env python3
"""v0.18.351 (job TEN OF TEN, owner 2027-01-01): a driver with no zone belongs to the all-zones admins. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 351), c['version']
z = c['adminListFilters']['carZones']['noZone']
for w in ('A car with no zone is in no zone', 'v0.18.351', 'a driver with no zone follows the same rule for his money', 'read and changed only by an all-zones admin (else 403 zone_out_of_scope)',
          'the admin who asked still sees his own', 'From the moment the driver has a zone its admins act as for any driver'):
    assert w in z, w
assert 'a driver with no zone: any' in json.dumps(c['driverCountryFirst']['adminSet'])
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.351 (' in md and 'contract.json#adminListFilters.carZones.noZone' in md
print('v0.18.351 ok')
