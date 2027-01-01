#!/usr/bin/env python3
"""v0.18.350 (job TEN OF TEN, owner 2027-01-01): a closed offer carries no places and no measures to its driver. Seven
fields of Offer leave the required list; nothing removed or renamed; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
y = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 350), c['version']
rule = c['driverOffers']['closedOffer']
offer = y['components']['schemas']['Offer']
seven = ['pickup', 'dropoff', 'stops', 'pickupEtaSeconds', 'pickupMeters', 'tripSeconds', 'tripMeters']
for field in seven:
    assert field in offer['properties'] and field not in offer['required'], field
    assert 'not sent to a driver on a closed offer' in offer['properties'][field]['description'], field
    assert field in rule, field
assert 'routePolyline' in rule and 'routePolyline' not in offer['required']
for field in ('offerId', 'tripId', 'kind', 'status', 'version', 'expiresAt', 'fare', 'driverEarnings', 'categoryId', 'paymentMethod'):
    assert field in offer['required'], field
for words in ('v0.18.350', 'its time is not over', 'while the trip is his and not ended', 'Staff read offers whole'):
    assert words in rule, words
for path in ('/driver/offers', '/driver/offers/{offerId}', '/driver/offers/stream'):
    assert rule in y['paths'][path]['get']['description'], path
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.350 (' in md and 'driverOffers.closedOffer' in md
print('v0.18.350 ok')
