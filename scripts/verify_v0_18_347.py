#!/usr/bin/env python3
"""v0.18.347 (job TEN OF TEN, owner 2027-01-01): rule l12 also holds for a driver who may not drive: at
once when he is blocked, and again when his current trip ends. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 347), c['version']
WHO = 'account not active, car or fleet not approved, or a required paper past its end date'
t = [r for r in c['transitions'] if r['command'] == 'release' and r['actor'] == 'system' and r.get('when') == 'live']
assert len(t) == 1 and (t[0]['from'], t[0]['to']) in ((['accepted'], 'searching'), ('accepted', 'searching')), t
l12 = c['lifecycle0_18_50']['l12']
for text in (t[0]['note'], l12):
    assert 'failed for silence' in text and 'v0.18.347' in text and WHO in text, text
for text in (t[0]['note'], l12):
    assert 'at once when his account, car or fleet is blocked while he still drives' in text and 'checked again when his current trip ends' in text, text
assert 'not only when he accepted it' in l12
assert 'driver_changed' in t[0]['note']
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.347 (' in md and WHO in md
print('v0.18.347 ok')
