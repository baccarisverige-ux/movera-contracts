#!/usr/bin/env python3
"""v0.18.306: the ride and the persons beside a support ticket (contract.json#ticketContext): two admin reads, every part
says what it is, and no personal data beyond the first name can be in the answers. Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 306), c['version']
T = c['ticketContext']
assert T['lowRatingMaxStars'] == 3 and T['reportsLimit'] == 50
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = o['components']['schemas']
for path, schema in (('/admin/tickets/{ticketId}/context', 'TicketContext'), ('/admin/tickets/{ticketId}/context/reports', 'TicketReports')):
    assert list(o['paths'][path]) == ['get'], path
    g = o['paths'][path]['get']
    assert g['x-permission'] == 'support.reply' and g['x-actor'] == ['admin'] and g['x-read-only'] is True
    assert g['responses']['200']['content']['application/json']['schema']['$ref'].endswith('/' + schema)
    assert not [p for p in g['parameters'] if p.get('in') == 'query'], 'no id can be sent beside the ticket'
NEVER = {'phone', 'email', 'lastName', 'personalNumber', 'dateOfBirth', 'licenseNumber', 'taxiLicenseNumber', 'iban', 'bank', 'bankAccount', 'last4', 'brand',
         'homeAddress', 'homeArea', 'position', 'location', 'driverPosition', 'pin', 'pickupPin', 'fileUrl', 'fileId', 'url', 'resolution', 'adminNote'}
def walk(node, where):
    if isinstance(node, dict):
        props = node.get('properties')
        if isinstance(props, dict):
            assert not NEVER & set(props), (where, NEVER & set(props))
            if 'state' in props and 'why' in props:
                assert props['state']['enum'] == ['present', 'none', 'not_readable'] and node['required'] == ['state'], where
                assert props['why']['enum'] == ['failed', 'no_right', 'not_kept'], where
            assert node.get('additionalProperties') is False, where
        for k, v in node.items():
            walk(v, where + '/' + str(k))
    elif isinstance(node, list):
        for v in node:
            walk(v, where)
for name in ('TicketContext', 'TicketContextRide', 'TicketContextRider', 'TicketContextDriver', 'TicketReports', 'TicketPersonReports'):
    walk(S[name], name)
for k in ('who', 'scope', 'parts', 'never', 'erased', 'safety', 'reports', 'log'):
    assert T[k], k
for w in ('phone number', 'e-mail', 'bank or card number', 'identity', 'picture'):
    assert w in T['never'], w
for w in ('holds the conversation', 'Super admin', 'incidents.read', 'no_right', 'safetyHidden'):
    assert w in T['safety'], w
assert 'ride.safetyCases' in T['log'], 'log'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.306 (RIDE AND PERSONS BESIDE A SUPPORT TICKET' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.306 the ride and the persons beside a support ticket: ok')
