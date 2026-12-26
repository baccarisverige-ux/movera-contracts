#!/usr/bin/env python3
"""v0.18.324: the rider's notification list and counts leave out the moments of a ride. Text only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 324), c['version']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert "v0.18.324 (RIDER'S NOTIFICATION LIST" in md + open('CHANGELOG.md', encoding='utf-8').read()
note, G = c['riderTripPush']['note'], c['driverNoticeGroups']
assert 'v0.18.324' in note
new = note[note.index('v0.18.324'):]
for kind in ('trip_update', 'reservation_reminder', 'reservation_driver_found', 'reservation_no_driver', 'reservation_no_driver_found',
             'trip_message', 'reservation_rider_blocked', 'ride_check', 'call_ringing'):
    assert kind in new.replace(',', ' ').split(), kind
for t in ('written and pushed as before', 'Every other kind', "A driver's list and counts do not change"):
    assert t in new, t
assert 'riderTripPush.note' in G['unreadCounts'] and 'All / Messages / Receipts / Promotions' in G['rider']
assert 'no longer stand' in c['bookLater']['push']['note']
print("v0.18.324 the rider's notification list without the moments of a ride: ok")
