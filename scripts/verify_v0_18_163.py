#!/usr/bin/env python3
"""v0.18.163 (live traffic for trip times; owner 2026-11-25 "Google trafic réel"): contract.json#liveTraffic (provider,
route sources, fallback, uses, setting, defaults, rider, apps), Quote.tripSeconds / tripMeters / routeSource and
DispatchDocument.liveTraffic in openapi, the CONTRACT.md note and the v0.18.158 note moved word for word to
CHANGELOG.md (Rule 21 / Rule 25). Run by scripts/verify.sh from the repository root (own file, Rule 25)."""
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 163), 'version 0.18.163 or later'
lt = c['liveTraffic']
assert lt['since'] == '0.18.163' and lt['provider'] == 'google_traffic', 'provider'
assert lt['routeSources'] == ['google', 'osrm', 'estimate'], 'sources'
assert 'no departureTime' in lt['request'] and 'TRAFFIC_AWARE' in lt['request'] and 'routes.duration,routes.distanceMeters' in lt['request'] and 'never logged' in lt['request'], 'request'
assert lt['fallback'].startswith('google -> estimate') and 'system_health:live_traffic' in lt['fallback'], 'fallback'
assert 'open street map' in lt['noOsrm'] and 'polyline' in lt['calls']['quote'] and 'NO calls' in lt['calls']['duringTrip'], 'owner cheapest method'
assert lt['recall']['defaults'] == {'offRouteMeters': 200, 'offRouteSeconds': 30, 'behindMinutes': 5}, 'recall defaults'
assert 'encodedPolyline' in lt['request'], 'field mask polyline'
assert lt['defaultOnCountries'] == ['SE', 'FR'] and 'DispatchDocument.liveTraffic' in lt['setting'], 'setting'
assert 'Driver app: no code change' in lt['apps'] and 'GET /routes/driving' in lt.get('navigationBefore194', lt['navigation']) and 'never calls Google' in lt.get('navigationBefore194', lt['navigation']) and 'placeholder 600' in lt['rider'], 'apps'
spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']
q = S['Quote']
assert q['properties']['routeSource']['enum'] == ['google', 'osrm', 'estimate'], 'Quote.routeSource'
for k in ('tripSeconds', 'tripMeters', 'routeSource'):
    assert k not in q['required'], 'Quote.' + k + ' optional'
d = S['DispatchDocument']
assert d['properties']['liveTraffic']['required'] == ['on'] and d['properties']['liveTraffic']['properties']['offRouteMeters']['maximum'] == 2000 and 'liveTraffic' not in d['required'], 'DispatchDocument.liveTraffic'
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'CONTRACT.md title'
assert '\nv0.18.163 (live traffic for trip times;' in md + ch, 'CONTRACT.md note'
assert 'v0.18.163 (live traffic; Rule 21 / Rule 25: moved from CONTRACT.md word for word' in ch, 'CHANGELOG move line'
assert '\nv0.18.158 (crash catcher;' in ch, 'v0.18.158 note moved'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
assert spec['components']['schemas']['TripEta']['properties']['source']['enum'][0] == 'google', 'TripEta.source google'
assert 'v0.18.163' in spec['paths']['/routes/driving/{coordinates}']['get']['description'], 'navigation'
print('v0.18.163 live traffic: ok')
