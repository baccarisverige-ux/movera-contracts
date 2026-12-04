#!/usr/bin/env python3
# v0.18.202 (owner 2026-12-04 driver "Meddelanden" tab; Fable decisions, Rules plan/screens-2026-12-04-driver-messages/):
# Notification.group / important / data.deviceName, list filters group / excludeGroup, GET /notifications/unread-counts,
# the one kind -> group table (fixtures/notice_groups.json), new kinds payout_sent / earnings_summary / movera_message and
# SupportTicket.origin (contract.json#driverNoticeGroups, openapi part 2160). Fixtures: fixtures/notifications.json.
import json, re, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 202), 'version 0.18.202 or later'
spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']

def ok(schema, v):
    """Small JSON-schema check (no jsonschema in CI): $ref, oneOf, type, enum, const, pattern, required, properties, additionalProperties, items, min/max."""
    if '$ref' in schema:
        return ok(S[schema['$ref'].split('/')[-1]], v)
    if 'oneOf' in schema:
        return sum(ok(x, v) for x in schema['oneOf']) == 1
    if 'if' in schema and ok({k: x for k, x in schema['if'].items()}, v) and not ok(schema['then'], v):
        return False
    if 'allOf' in schema and not all(ok(x, v) for x in schema['allOf']):
        return False
    t = schema.get('type')
    types = {'string': str, 'boolean': bool, 'object': dict, 'array': list, 'null': type(None)}
    if t == 'integer':
        if not isinstance(v, int) or isinstance(v, bool): return False
    elif t in types and not isinstance(v, types[t]):
        return False
    if 'enum' in schema and v not in schema['enum']: return False
    if 'const' in schema and v != schema['const']: return False
    if isinstance(v, str) and 'pattern' in schema and not re.search(schema['pattern'], v): return False
    if isinstance(v, int) and not isinstance(v, bool):
        if 'minimum' in schema and v < schema['minimum']: return False
        if 'maximum' in schema and v > schema['maximum']: return False
    if isinstance(v, dict):
        if any(k not in v for k in schema.get('required', [])): return False
        props = schema.get('properties', {})
        for k, x in v.items():
            if k in props:
                if not ok(props[k], x): return False
            elif schema.get('additionalProperties') is False:
                return False
    if isinstance(v, list) and 'items' in schema and not all(ok(schema['items'], x) for x in v): return False
    return True

N = S['Notification']
fx = json.load(open('fixtures/notifications.json'))
for k in fx['valid']:
    assert ok(N, k['payload']), 'valid Notification refused: ' + k['id']
for k in fx['invalid']:
    assert not ok(N, k['payload']), 'invalid Notification accepted: ' + k['id']
ids = {k['id'] for k in fx['valid']}
assert {'movera_message_important', 'old_payload_no_group', 'signed_in_elsewhere_device'} <= ids
assert 'unknown_group' in {k['id'] for k in fx['invalid']}

# Additive only: the rider parses these by hand (never renamed, removed or retyped).
for f in ('notificationId', 'title', 'kind', 'body', 'at', 'read', 'tripId', 'deepLink'):
    assert f in N['properties'], f
assert N['properties']['read'] == {'type': 'boolean'} and N['properties']['at'] == {'$ref': '#/components/schemas/Timestamp'}
assert N['required'] == ['notificationId', 'audience', 'kind', 'title', 'body', 'at', 'read'], 'group / important stay optional'
assert S['NotificationPage']['allOf'][1]['properties']['items']['items'] == {'$ref': '#/components/schemas/Notification'}

# The one table: every kind once, a valid group, the Fable mapping exactly.
g = json.load(open('fixtures/notice_groups.json'))
d = c['driverNoticeGroups']
assert d['since'] == '0.18.202' and d['table'] == 'fixtures/notice_groups.json' and g['since'] == '0.18.202'
assert g['groups'] == d['groups'] == ['trips', 'money', 'account', 'messages']
assert N['properties']['group']['enum'] == g['groups'] and N['properties']['important']['type'] == 'boolean'
assert N['properties']['data']['properties']['deviceName']['type'] == 'string'
kinds = [k['kind'] for k in g['kinds']]
assert len(kinds) == len(set(kinds)), 'a kind listed twice'
for k in g['kinds']:
    assert re.fullmatch(r'[a-z][a-z0-9_]{0,61}(_\*)?', k['kind']), k['kind']
    assert k['group'] in g['groups'], k
    assert k['important'] in (True, False), k
for grp in g['groups']:
    assert set(g['labels'][grp]) == {'sv', 'fr', 'en'}
assert g['labels']['messages']['sv'] == 'Meddelanden' and g['labels']['money']['sv'] == 'Pengar'
want = {
    'trips': ['reservation_*', 'heading_not_to_rider', 'trip_taken_back', 'next_trip_cancelled', 'driver_trip_update', 'route_change', 'ride_check', 'driver_pay_changed'],
    'money': ['payout_sent', 'earnings_summary'],
    'account': ['fleet_*', 'document_*', 'vehicle_*', 'finish_sign_up', 'driver_pay_movera', 'driver_refund_taken', 'signed_in_elsewhere', 'phone_changed', 'email_changed', 'review_warning', 'set_offline'],
    'messages': ['support_reply', 'movera_message'],
}
for grp, ks in want.items():
    assert sorted(k['kind'] for k in g['kinds'] if k['group'] == grp and k['kind'] in sum(want.values(), [])) == sorted(ks), grp
def look(kind):
    # contract.json#driverNoticeGroups.precedence: exact first, then the longest wildcard, else no group.
    ex = [k for k in g['kinds'] if k['kind'] == kind]
    if ex: return ex[0]['group'], ex[0]['important']
    wc = sorted((k for k in g['kinds'] if k['kind'].endswith('_*') and kind.startswith(k['kind'][:-1])), key=lambda k: -len(k['kind']))
    return (wc[0]['group'], wc[0]['important']) if wc else (None, False)
extra = [k for k in g['kinds'] if k['kind'] not in sum(want.values(), [])]
for k in extra:  # extra rows are exact kinds that only raise important inside a listed wildcard of the same group
    assert not k['kind'].endswith('_*') and k['important'] is True, k
    assert any(x.endswith('_*') and k['kind'].startswith(x[:-1]) and grp == k['group'] for grp, xs in want.items() for x in xs), k
for kind, exp in {'document_rejected': ('account', True), 'document_approved': ('account', False), 'vehicle_blocked': ('account', True),
                  'vehicle_approved': ('account', False), 'reservation_lost': ('trips', True), 'reservation_new': ('trips', False),
                  'set_offline': ('account', True), 'support_reply': ('messages', False), 'movera_message': ('messages', True),
                  'fleet_invitation': ('account', False), 'driver_trip_update': ('trips', True), 'surge_started': (None, False)}.items():
    assert look(kind) == exp, (kind, look(kind))
assert 'exact kind overrides a wildcard' in c['driverNoticeGroups']['precedence'] and 'longest' in c['driverNoticeGroups']['precedence']
rk = g['reservationKinds']
assert len(rk['important']) + len(rk['notImportant']) == 17 and not set(rk['important']) & set(rk['notImportant'])
for kind in rk['important']: assert look(kind) == ('trips', True), kind
for kind in rk['notImportant']: assert look(kind) == ('trips', False), kind
assert 'movera_message_not_important' in {k['id'] for k in fx['invalid']}
assert set(d['newKinds']) == {'payout_sent', 'earnings_summary', 'movera_message'}
for k in ('precedence', 'note', 'server', 'important', 'filters', 'unreadCounts', 'moveraMessage', 'deviceName', 'driver', 'rider', 'admin'):
    assert isinstance(d[k], str) and d[k], k

# List filters and the counts endpoint.
P = spec['paths']
lp = {p.get('name'): p for p in P['/notifications']['get']['parameters']}
for name in ('group', 'excludeGroup'):
    p = lp[name]
    assert p['in'] == 'query' and p['required'] is False and p['schema']['type'] == 'array'
    assert p['schema']['items']['enum'] == g['groups'] and p['style'] == 'form' and p['explode'] is True
assert 'unreadOnly' in lp and 'cursor' in lp or any('Cursor' in str(p) for p in P['/notifications']['get']['parameters'])
uc = P['/notifications/unread-counts']['get']
assert uc['operationId'] == 'getNotificationUnreadCounts' and uc['x-actor'] == ['rider', 'driver']
r = uc['responses']['200']['content']['application/json']['schema']
assert r == {'$ref': '#/components/schemas/NotificationUnreadCounts'}
U = S['NotificationUnreadCounts']
assert U['required'] == ['total', 'important', 'byGroup', 'ungrouped'] and U['additionalProperties'] is False
assert list(U['properties']['byGroup']['properties']) == g['groups'] and U['properties']['byGroup']['required'] == g['groups']
assert ok(U, {'total': 7, 'important': 1, 'byGroup': {'trips': 2, 'money': 0, 'account': 1, 'messages': 3}, 'ungrouped': 1})
assert not ok(U, {'total': 7, 'important': 1, 'byGroup': {'trips': 2, 'money': 0, 'account': 1}, 'ungrouped': 0}), 'every group present'
assert not ok(U, {'total': -1, 'important': 0, 'byGroup': {'trips': 0, 'money': 0, 'account': 0, 'messages': 0}, 'ungrouped': 0})

# A Movera message is a support ticket opened by Movera.
o = S['SupportTicket']['properties']['origin']
assert o['enum'] == ['person', 'movera'] and o['default'] == 'person' and 'origin' not in S['SupportTicket']['required']

md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
assert "\nv0.18.202 (driver notice groups" in md + ch, 'note'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.202 ok')
