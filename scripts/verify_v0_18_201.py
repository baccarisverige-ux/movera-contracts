#!/usr/bin/env python3
# v0.18.201 (owner 2026-12-04, Rules plan/sentry-check-2026-12-04.md): Sentry test event, release DSN check and handled
# network errors (contract.json#sentryTest, openapi part 2150).
import json, re, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 201), 'version 0.18.201 or later'
t = c['sentryTest']
assert t['since'] == '0.18.201'
for k in ('note', 'test', 'switch', 'appSends', 'adminShows', 'dsnCheck'):
    assert isinstance(t[k], str) and t[k], k
assert t['testMessage'] == 'Movera Sentry test'
ne = t['netErrors']
assert list(ne['kinds']) == ['timeout', 'connection', 'tls', 'server', 'other']
assert 'default false' in ne['setting'] and 'Never HTTP 4xx' in ne['what'] and '5 minutes' in ne['rateLimit'] and '10' in ne['rateLimit']
assert 'query' in ne['event'] and 'bodies' in ne['event']
allow = c['sentry']['allow']['messages']
assert allow[0] == '[message removed]' and t['testMessage'] in allow and all(v in allow for v in ne['kinds'].values()), 'allowlist'
assert 'super' in t['test'] and 'sentry_switch_off' in t['test'] and 'sentry_test.request' in t['test']
dsn = re.search(r'\^https://\S+\$', t['dsnCheck']).group(0)
rx = re.compile(dsn)
assert rx.match('https://' + 'a' * 32 + '@o4512531880280064.ingest.de.sentry.io/4512531916521552')
assert rx.match('https://' + '0' * 32 + '@o1.ingest.sentry.io/2')
for bad in ('', ' https://' + 'a' * 32 + '@o1.ingest.sentry.io/2', 'https://' + 'a' * 31 + '@o1.ingest.sentry.io/2', 'https://' + 'a' * 32 + '@o1.ingest.evil.io/2', 'sntrys_token'):
    assert not rx.match(bad), bad
for k, v in t['texts'].items():
    assert set(v) == {'sv', 'fr', 'en'} and all(v.values()), k
o = yaml.safe_load(open('openapi.yaml'))
sc = o['components']['schemas']
sw = sc['SentrySwitch']['properties']
assert sw['netErrors']['type'] == 'boolean' and sw['testId']['pattern'] == '^[0-9a-f]{16}$' and sc['SentrySwitch']['required'] == ['on']
assert set(sc['AdminSentryTest']['required']) == {'app', 'testId', 'requestedAt', 'expiresAt'}
for n in ('AdminSentrySettings', 'AdminSentrySettingsCommand'):
    assert set(sc[n]['properties']['netErrors']['properties']) == {'rider', 'driver', 'admin'}, n
assert 'netErrors' not in sc['AdminSentrySettings']['required']
p = o['paths']['/admin/sentry/{app}/test']['post']
assert p['operationId'] == 'adminRequestSentryTest' and '202' in p['responses'] and '409' in p['responses']
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
assert '\nv0.18.201 (Sentry test event' in md + ch, 'note'
assert 'v0.18.201 (Sentry test event; Rule 21 / Rule 25: moved from CONTRACT.md word for word' in ch and 'the v0.18.195 note moved in v0.18.201' in md, 'move'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.201 ok')
