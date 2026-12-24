#!/usr/bin/env python3
"""v0.18.270 (N2's booked-ride pop-up, Rules claude/new-n2-report REPORT-N2 'Small server job'; session A 12:41): the timer that
marks a booked ride for the driver's Home pop-up sends driver_reservations_changed, so an open app learns it without the push.
Words only on contract.json#driverReservationsLive; the old 'when' text stays; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 270), c['version']
d = c['driverReservationsLive']
# contract.json#driverReservationsLive as it stood at 0.18.269 (a41da621), written here so a clone without history checks it too.
old = json.loads('{"note": "v0.18.45 §68 (Rules plan/LA-BUILD-PLAN-2026-11-06.md §1, owner Q7 \'Live push\' in decisions/driver-g15.md). Additive; X-Api-Version stays 0.5; no migration (built from the existing movera_trip_events NOTIFY); stateless (rule 33).", "stream": "GET /driver/config/stream", "kind": "driver_reservations_changed", "payload": {"eventId": "string, unique per event", "kind": "\'driver_reservations_changed\'", "tripId": "the trip that changed", "occurredAt": "timestamp of the trip event", "serverTime": "server clock when sent"}, "hintOnly": "The event is a hint only: it carries no reservation data. The app re-reads GET /driver/reservations?scope=open and ?scope=accepted; that GET alone decides which rides the driver sees. The SSE id stays the config version already sent (same pattern as rider_trip_changed), so Last-Event-ID stays that version.", "when": "Sent to every driver stream of the zone when a trip with scheduledAt in that zone changes (created, accepted, released, cancelled, rescheduled, started), and to the stream of the driver the trip names. A trip without scheduledAt (a now-ride) sends nothing. Sent only after the change commits; a rolled-back change sends nothing.", "app": "The driver app re-reads at sign-in, on every stream reconnect and on this event, and debounces bursts (at most 1 re-read per 2 s). Demo rides are cleared at sign-in. v0.18.63: the server closes the stream when it cannot guarantee delivery (its LISTEN connection reconnects); hints are not replayed, so the re-read on reconnect is what catches up.", "rule33": "Each server copy LISTENs once on movera_trip_events and fans out to its own streams; no shared in-memory state; the GET reads the database, so any copy can answer."}')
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
