#!/usr/bin/env python3
# v0.18.224 (AIRPORT-TERMINAL, owner 2026-12-14): airports with terminal pickup points and airlines, rider + admin routes,
# Place.airportPointId / airportLabel and the 30 m point rule (contract.json#airportPickup, fixtures/airport_pickup.json).
# Fails on the base (no airportPickup), passes here.
import json, math, re, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 224), 'version 0.18.224 or later'
A = c['airportPickup']
assert A['since'] == '0.18.224'
for k in ('note', 'airport', 'point', 'airline', 'toneColours', 'rider', 'admin', 'trip', 'validation', 'driver', 'riderApp', 'seed', 'migration'):
    assert isinstance(A[k], str) and A[k], k
assert A['tones'] == ['black', 'blue', 'lightBlue', 'darkBlue', 'grey', 'nearBlack', 'lightGrey', 'white']
assert '#3D72EE' in A['toneColours'] and '30 m' in A['validation'] and 'airport_point_invalid' in c['errors']['reason']
spec = yaml.safe_load(open('openapi.yaml'))
S, P = spec['components']['schemas'], spec['paths']
for p, m in (('/rider/airports', 'get'), ('/rider/airports/{airportId}', 'get'), ('/admin/airports', 'get'), ('/admin/airports/{airportId}', 'get'), ('/admin/airports/{airportId}', 'put')):
    assert m in P[p], (p, m)
assert P['/admin/airports/{airportId}']['put']['x-permission'] == 'zones.edit'
assert 'airportPointId' in S['Place']['properties'] and 'airportPointId' not in S['Place'].get('required', [])
assert S['AirportAirline']['properties']['tone']['enum'] == A['tones']
assert 'airport_point_invalid' in P['/trips']['post']['description'] and 'airport_point_invalid' in P['/quotes']['post']['description']

fx = json.load(open('fixtures/airport_pickup.json'))
ap = {a['airportId']: a for a in fx['airports']}
assert sorted(ap) == ['ARN', 'BMA', 'CDG', 'ORY']
assert [p['label'] for p in ap['ARN']['points']] == ['Terminals 2 & 3', 'Terminal 4', 'Terminal 5'], 'Arlanda: exactly 3 choices'
assert len(ap['BMA']['points']) == 1
assert [p['label'] for p in ap['CDG']['points']] == ['Terminal 1'] + ['Terminal 2' + x for x in 'ABCDEFG'] + ['Terminal 3']
assert [p['label'] for p in ap['ORY']['points']] == ['Orly 1', 'Orly 2', 'Orly 3', 'Orly 4']
assert set(fx['tones']) == set(A['tones'])
for a in fx['airports']:
    assert a['enabled'] is False, 'seeded airports start disabled'
    ids = [p['pointId'] for p in a['points']]
    assert len(ids) == len(set(ids)) and all(re.fullmatch(r'[a-z0-9_]{1,40}', x) for x in ids)
    for p in a['points']:
        assert p['confirmed'] is False, 'seed coordinates are unconfirmed'
    for l in a['airlines']:
        assert l['confirmed'] is False and re.fullmatch(r'[A-Z]{1,3}', l['initials']) and l['tone'] in A['tones']
        assert l['pointIds'] and all(x in ids for x in l['pointIds']), (a['airportId'], l['airlineId'])
assert ap['CDG']['airlines'][0]['pointIds'] == ['cdg_2f', 'cdg_2e'], 'Air France 2F/2E opens the pop-up'

def hav(a, b):
    p1, p2 = math.radians(a['lat']), math.radians(b['lat']); dp = p2 - p1; dl = math.radians(b['lng'] - a['lng'])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(h))
for case in fx['validation']:
    a = ap[case['airport']]; pk = case['pickup']
    pt = next((p for p in a['points'] if p['pointId'] == pk['airportPointId']), None)
    ok = case['enabled'] and pt is not None and hav(pt, pk) <= 30
    assert ok == case['ok'], case['name']
    if ok:
        assert case['label'] == a['code'] + ' · ' + pt['label']
print('v0.18.224 airport pickup: ok')
