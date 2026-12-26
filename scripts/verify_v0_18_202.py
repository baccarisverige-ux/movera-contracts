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
    """Small JSON-schema check (oneOf is checked together with the rest of the schema) (no jsonschema in CI): $ref, oneOf, type, enum, const, pattern, required, properties, additionalProperties, items, min/max."""
    if '$ref' in schema:
        return ok(S[schema['$ref'].split('/')[-1]], v)
    if 'oneOf' in schema and sum(ok(x, v) for x in schema['oneOf']) != 1:
        return False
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
    if isinstance(v, (list, str)) and (len(v) < schema.get('minItems', schema.get('minLength', 0)) or len(v) > schema.get('maxItems', schema.get('maxLength', 10**9))):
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
    'money': ['payout_sent', 'earnings_summary', 'bank_changed', 'bank_approved', 'bank_refused'],  # + bank_changed in v0.18.226 (payoutHold.bankChange)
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
                  'set_offline': ('account', True), 'support_reply': ('messages', True), 'movera_message': ('messages', True),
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

# Step 3 (Fable 2026-12-05): Movera messages: single send origin movera, bulk send, reopen no-op, reply kind, read on open.
assert look('document_expired') == ('account', True) and look('document_expiring') == ('account', False)
ms = d['moveraSend']
for k in ('single', 'bulk', 'all', 'reply', 'reopen', 'readOnOpen', 'permission', 'driverInbox', 'unreadForAdmin'):
    assert isinstance(ms[k], str) and ms[k], k
assert ms['defaultTitle'] == {'sv': 'Meddelande från Movera', 'fr': 'Message de Movera', 'en': 'Message from Movera'}
assert ms['permission'] == 'support.reply' and ms['bulkMaxIds'] == 500 and ms['batchSize'] == 200
B = P['/admin/drivers/messages']['post']
assert B['operationId'] == 'adminBulkMessageDrivers' and B['x-permission'] == 'drivers.broadcast'
assert {'$ref': '#/components/parameters/IdempotencyKey'} in B['parameters']
assert B['requestBody']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/AdminDriverBulkMessageCommand'}
assert B['responses']['202']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/AdminDriverBulkMessageResult'}
BC = S['AdminDriverBulkMessageCommand']
assert BC['additionalProperties'] is False and BC['required'] == ['title', 'body']
assert ok(BC, {'driverIds': ['drv_1', 'drv_2'], 'title': 'Hej', 'body': 'Nya regler'}) and ok(BC, {'all': True, 'title': 'Hej', 'body': 'x'})
assert not ok(BC, {'driverIds': ['drv_1'], 'all': True, 'title': 'Hej', 'body': 'x'}), 'driverIds or all, not both'
assert not ok(BC, {'title': 'Hej', 'body': 'x'}), 'driverIds or all needed'
assert not ok(BC, {'all': False, 'title': 'Hej', 'body': 'x'}), 'all is only true'
assert not ok(BC, {'driverIds': [], 'title': 'Hej', 'body': 'x'}), 'at least one id'
BR = S['AdminDriverBulkMessageResult']
assert BR['required'] == ['sendId', 'queued', 'sentBy', 'sentAt'] and ok(BR, {'sendId': 'snd_1', 'queued': 3, 'sentBy': 'adm_1', 'sentAt': '2026-12-05T08:00:00Z'})
G = P['/admin/drivers/messages/{sendId}']['get']
assert G['responses']['200']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/AdminDriverBulkMessageStatus'}
assert set(S['AdminDriverBulkMessageStatus']['properties']) >= {'sendId', 'queued', 'sent', 'skipped', 'done', 'sentBy', 'sentAt', 'all'}
pm = S['AdminPersonMessageCommand']
assert pm['required'] == ['text'] and pm['properties']['title']['maxLength'] == 80, 'single send: optional title'
assert 'origin movera' in P['/admin/drivers/{driverId}/message']['post']['description']
assert 'no-op' in P['/admin/tickets/{ticketId}/reopen']['post']['description']
assert 'movera_message' in P['/admin/tickets/{ticketId}/reply']['post']['description']
assert 'marks read' in P['/support/tickets/{ticketId}']['get']['description']
tp = {p.get('name'): p for p in P['/admin/tickets']['get']['parameters']}
assert tp['origin']['schema']['enum'] == ['person', 'movera']
assert S['SupportTicket']['properties']['unreadForAdmin']['type'] == 'boolean' and 'unreadForAdmin' not in S['SupportTicket']['required']

# Step 3 fixes + step 4 (Fable 2026-12-05).
assert 'created at or before sentAt' in ms['all'] and 'never more than queued' in ms['all']
dr = S['AdminDriverBulkMessageCommand']['properties']['dryRun']
assert dr['type'] == 'boolean' and 'dryRun' in ms and 'same query' in ms['dryRun']
assert P['/admin/drivers/messages']['post']['responses']['200']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/AdminDriverBulkMessageCount'}
assert S['AdminDriverBulkMessageCount']['required'] == ['queued']
cl = P['/admin/tickets/{ticketId}/close']['post']
assert cl['x-permission'] == 'support.reply' and 'no notice' in ms['close'] and 'not_movera_ticket' in ms['close']
pa = d['preferredAreaNotice']
assert pa['kinds'] == ['reservation_new', 'reservation_popup'] and 'homeArea' in pa['homeArea'] and 'withoutAreas' not in pa
# Fable 2026-12-05: the no-areas rule is a zone setting; default = the old behaviour (notify), so a deploy changes nothing.
assert pa['setting'] == 'DriverAppConfig.reservations.noticeWithoutPreferredAreas' and 'default true' in pa['settingNote'] and 'false' in pa['settingNote']
assert c['configDefaults']['reservations']['noticeWithoutPreferredAreas'] is True
assert json.load(open('fixtures/config/driver_app_config.json'))['reservations']['noticeWithoutPreferredAreas'] is True
nw = S['DriverReservations']['properties']['noticeWithoutPreferredAreas']
assert nw['type'] == 'boolean' and nw['default'] is True
# Fable 2026-12-05: support_reply important only for rows written after the deploy; old rows stay false.
assert 'stay important false' in d['importantFrom'] and 'support_reply' in d['importantFrom']
dn = d['signedInElsewhere']
for l in ('sv', 'fr', 'en'):
    assert '{device}' in dn['withDevice']['body'][l] and '{device}' not in dn['withDevice']['title'][l]
assert dn['maxLength'] == 60 and 'raw user agent' in dn['note']
ps = d['payoutSent']
assert ps['kind'] == 'payout_sent' and ps['deepLink'] == 'movera-driver://payouts/{payoutId}' and ps['data'] == ['payoutId', 'amount']
for l in ('sv', 'fr', 'en'):
    assert '{amount}' in ps['texts']['body'][l]
assert look('payout_sent') == ('money', False) and 'earnings_summary' in [k['kind'] for k in g['kinds']]

# Step 4d (Fable 2026-12-05): X-Movera-Client on sign-in and token refresh.
import re as _re
ch = c['headers']['X-Movera-Client']
cl = d['clientHeader']
assert cl['maxLength'] == 120 and cl['optional'] is True and 'web' in cl['web'] and 'never' in cl['web']
pat = _re.compile(cl['pattern'])
fxc = json.load(open('fixtures/client_header.json'))
for v in fxc['valid']:
    assert pat.fullmatch(v['value']) and len(v['value']) <= 120, v
    assert v['deviceName'] == ('iPhone' if '(iOS' in v['value'] else 'Android phone')
for v in fxc['invalid']:
    assert not pat.fullmatch(v), v
assert 'MoveraDriver/1.4.0 (iOS 26.1)' in ch and 'Never sent by the web' in ch
for path in ('/auth/otp/verify', '/auth/provider', '/auth/refresh'):
    ps = [p for p in P[path]['post']['parameters'] if p.get('$ref') == '#/components/parameters/MoveraClient']
    assert ps, path
mc = spec['components']['parameters']['MoveraClient']
assert mc['in'] == 'header' and mc['name'] == 'X-Movera-Client' and mc['required'] is False and mc['schema']['maxLength'] == 120 and mc['schema']['pattern'] == cl['pattern']

# Owner 2026-12-05 answers: bulk / all need their own permission; single sends stay on support.reply.
AP = c['adminPermissions']
assert 'drivers.broadcast' in AP['values'] and 'drivers.broadcast' in AP['groups']['act'] and len(AP['values']) >= 35  # v0.18.213: later versions may add permissions (riders.promotions.start / .look)
assert ms['permission'] == 'support.reply' and ms['bulkPermission'] == 'drivers.broadcast'
assert P['/admin/drivers/messages']['post']['x-permission'] == 'drivers.broadcast'
assert P['/admin/drivers/messages/{sendId}']['get']['x-permission'] == 'drivers.broadcast'
assert P['/admin/drivers/{driverId}/message']['post']['x-permission'] == 'support.reply'

md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
assert "\nv0.18.202 (driver notice groups" in md + ch, 'note'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.202 ok')
