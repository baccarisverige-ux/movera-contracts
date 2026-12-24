#!/usr/bin/env python3
"""v0.18.269 (L's two points on 0.18.267 35ea5542, via session A 12:29): (1) the running clock behind GeoFix.ageAtSendMs keeps
counting while the phone sleeps; (2) a phone that gives no width: accuracy 0 is sent and the server counts 0 as unknown (wide),
never as a precise fix. Words only on contract.json#sendAge; the 0.18.267 texts stay; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 269), c['version']
sa = c['sendAge']
# contract.json#sendAge as it stood at 0.18.267 (35ea5542), written here so a clone without history checks it too.
old = json.loads('{"since": "0.18.267", "note": "v0.18.267 (AGE AT SENDING; the boss\'s location decision 2026-12-24 11:42 UTC, Rules plan/reports/rider-location/BOSS-READING.md \'Decided on N5\'s seven findings\' point 4; leading session 11:42; Rule 0; X-Api-Version stays `0.5`; additive, optional; openapi part 2680; follows v0.18.266; the quick reply stays on top of the line (02:51 rule)): every position the driver app sends may carry its age at sending, so the server can place it on its own clock without trusting the phone\'s date. The app holds nothing back and corrects no time; the server alone judges.", "field": "GeoFix.ageAtSendMs (optional, whole milliseconds, 0 or more; driver app only): how long before the request left the phone this position was obtained from the phone\'s location service, counted with the phone\'s running clock (a stopwatch that does not jump when the phone\'s date is changed), not a date. measuredAt stays the position\'s own time as the phone gave it and never changes; lat, lng, accuracy, heading, speedMps, moving and resentAt keep their meaning. A position sent again (resentAt, contract.json#staleFix) counts its age from when the phone first gave it, so its ageAtSendMs is large.", "where": "Every GeoFix the driver app sends to the server: the fixes of POST /driver/location, and the location in the bodies of POST /driver/availability, POST /trips/{tripId}/arrive, POST /driver/trips/{tripId}/stops/{i}/arrive and the SOS. Each position carries its own age (one batch can hold positions of different ages).", "width": "GeoFix.accuracy (the width, metres) is always sent with every position, also when it is wide: the app never leaves a position out, never swaps it for an older \'better\' one and never sends a width it did not get. What counts as wide is the server\'s ONE number, not the app\'s.", "appHoldsNothingBack": "The driver app sends each position as the phone gave it, with its width and its age at sending. It keeps no clock difference to the server and corrects no time (no offset added to measuredAt or to any other time it sends).", "server": "The server works out the position\'s time on its own clock as the time it received the request minus ageAtSendMs, and uses that wherever the age of a PLACE counts. It is the only judge of what a wide, old or late position may decide (each rule says so where it reads a position); a value it cannot believe is treated as no value (in doubt, the position is kept and no decision is made on it).", "oldApps": "A driver app without ageAtSendMs (builds before it, e.g. 93 to 96): the server works out the phone\'s lag per batch from that batch alone (the request\'s received time against the batch\'s own times); nothing is remembered per driver; a batch that waited without network cannot be told from a wrong clock, so in doubt the position is kept and its age is not trusted for a decision.", "notOut": "ageAtSendMs is never sent out by the server: not in TripProjection.driverLocation, realtime events, LiveDriver, the share page or any other view.", "backwardCompatible": "Additive and optional: a body without ageAtSendMs is accepted exactly as before; nothing is removed or renamed; X-Api-Version stays 0.5. A negative or non-whole value is 400 invalid_request invalid_body (the schema)."}')
for k, v in old.items():
    assert sa[k] == v, 'the 0.18.267 text stays: ' + k
sl = sa['clockInSleep']
assert sl.startswith('v0.18.269') and 'NEXT version' not in sl
for w in ('keeps counting while the phone sleeps', 'not a stopwatch that stands still', 'ageAtSendMs'):
    assert w in sl, w
nw = sa['noWidth']
assert nw.startswith('v0.18.269')
for w in ('accuracy 0', 'unknown', 'wide', 'never as', '50 m'):
    assert w in nw, w
y = open('openapi.yaml', encoding='utf-8').read()
assert 'v0.18.269 (contract.json#sendAge' in y
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
print('v0.18.269 age at sending: clock in sleep, no width: ok')
