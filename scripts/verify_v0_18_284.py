#!/usr/bin/env python3
"""v0.18.284 (job A 1, 2026-12-25): the push for an incoming call is sent to every push device of the callee, also when a trip
stream is open. Only added text on contract.json#inAppCalls.push.when; the old text stays; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 284), c['version']
p = c['inAppCalls']['push']
# contract.json#inAppCalls.push.when as it stood at 0.18.272, written here so a clone without history checks it too.
old = json.loads('"On call_ringing the server also sends a push to every push device of the callee that has no open trip stream (no SSE connection for that trip): kind call_ringing, data { tripId, callId }, deepLink movera://trips/{tripId}/call (rider) / movera-driver://trips/{tripId}/call (driver), not stored in GET /notifications, sent even with Rider.consents.rideUpdates false (a service message). The app opens on the incoming-call sheet while the call still rings; a call that is no longer ringing shows nothing. v0.18.252 (leading session 2026-12-23 01:29, L-RING-CLOCK-AHEAD; only added): data also carries occurredAt (when the call started ringing, server clock, UTC) and serverTime (when the push was made). The app judges whether the call may still ring from serverTime − occurredAt against ringSeconds, never from its own clock. Absent (an older server): as before. v0.18.253 (L-CALL-PUSH-LATE, L 2026-12-23; said plainly): serverTime and occurredAt are both set when the push is made, so their difference is near 0 however late the phone gets the push; they cannot show a late push, only a push the server itself made late (serverTime − occurredAt ≥ ringSeconds: show nothing). The server decides: the sheet shows Answer and Decline, and Answer is POST /calls/{callId}/answer; a call that no longer rings answers 409 invalid_transition, reason call_not_live, and the app closes the sheet without \'Call failed\' and without a sound. The app never decides from its own clock."')
assert p['when'].startswith(old) and p['when'] != old, 'the old when text stays, text added'
new = p['when'][len(old):]
assert new.startswith(' v0.18.284 (A 1')
for t in ("it replaces 'that has no open trip stream'", 'every push device of the callee, also when a trip stream is open',
          'does not say that the app is on the screen', 'does not show the push'):
    assert t in new, t
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert new.strip() in o['paths']['/trips/{tripId}/call']['post']['description'], 'openapi says it too'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.284 (CALL PUSH ALWAYS' in notes
print('v0.18.284 the call push is always sent: ok')
