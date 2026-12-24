#!/usr/bin/env python3
"""v0.18.270 (N2's booked-ride pop-up, Rules claude/new-n2-report REPORT-N2 'Small server job'; session A 12:41): the timer that
marks a booked ride for the driver's Home pop-up sends driver_reservations_changed, so an open app learns it without the push.
Words only on contract.json#driverReservationsLive; the old 'when' text stays; X-Api-Version 0.5."""
import json, subprocess
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 270), c['version']
d = c['driverReservationsLive']
old = json.loads(subprocess.check_output(['git', 'show', 'a41da621:contract.json']))['driverReservationsLive']
assert d['when'].startswith(old['when']) and d['when'] != old['when'], 'the old when text stays, one sentence added'
assert 'popupMarked' in d['when'][len(old['when']):]
p = d['popupMarked']
assert p.startswith('v0.18.270') and 'NEXT version' not in p
for w in ('Home pop-up', 'popup: true', 'driver_reservations_changed', 'requested', 'homePopup', 'reservation_popup', 'hint only', 'after the change commits'):
    assert w in p, w
for k, v in old.items():
    if k != 'when':
        assert d[k] == v, k
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.270 (BOOKED RIDE POP-UP HINT' in notes
print('v0.18.270 pop-up mark sends the reservations hint: ok')
