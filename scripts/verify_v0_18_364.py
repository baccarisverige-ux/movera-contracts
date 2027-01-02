#!/usr/bin/env python3
"""v0.18.364 (job TEN OF TEN, owner 2027-01-02): a ride now is refused with the existing active_trip_exists while a booked ride
of the rider is going, as GET /rider/trips/active names it. Words only; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
y = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 364), c['version']
rule = c['bookLater']['oneRideAtATime']
for words in ('409 conflict, reason active_trip_exists', 'while a booked ride of the rider is going', 'the ride GET /rider/trips/active names', 'a booked ride that waits or is held from the list does not refuse'):
    assert words in rule, words
said = y['paths']['/trips']['post']['responses']['409']['description']
assert said.count(rule) == 1 and 'booked_rides_limit' in said and 'rider_debt_above_max' in said, 'the older words stay'
assert 'GET /rider/trips/active returns' in c['bookedRideSeen']['activeTrip'] and 'get' in y['paths']['/rider/trips/active']
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.364 (' in md and 'contract.json#bookLater.oneRideAtATime' in md
print('v0.18.364 ok')
