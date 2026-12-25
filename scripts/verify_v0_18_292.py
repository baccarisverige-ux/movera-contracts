#!/usr/bin/env python3
"""v0.18.292 (job W1-11, 2026-12-25): late give-backs of booked rides pause new ones on the server; the switch
reservations.latePause is off by default (the server as before). Only added; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 292), c['version']
r = c['configDefaults']['reservations']
assert r['latePause'] is False, 'default = the server before'
assert (r['driverLateCancelHours'], r['lateCancelLimit'], r['lateCancelPeriodDays'], r['pauseDays']) == (1, 2, 7, 7)
assert set(c['bookLater']['driver']['latePause']) == {'note', 'setting', 'counts', 'pause', 'effect', 'page'}
assert 'reservations_paused' in c['bookLater']['errors'] and 'reservations_off' in c['bookLater']['errors']
assert 'lateEta' in c['bookedTakeBack']['notUsed'] and 'lateEta' in r, 'said, not removed'
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
s = o['components']['schemas']
assert s['DriverReservations']['properties']['latePause']['default'] is False
page = s['DriverReservationPage']
assert page['required'] == ['items', 'nextCursor'], 'the new fields are optional'
assert {'pausedUntil', 'lateCancels'} <= set(page['properties'])
assert 'reservations_paused' in o['paths']['/driver/reservations/{tripId}/accept']['post']['description']
assert json.load(open('fixtures/config/driver_app_config.json', encoding='utf-8'))['reservations']['latePause'] is False
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.292 (LATE GIVE-BACKS PAUSE' in notes and notes.count('v0.18.286 (BOOKED START ON EVERY DOOR') == 1
print('v0.18.292 late give-backs pause booked rides: ok')
