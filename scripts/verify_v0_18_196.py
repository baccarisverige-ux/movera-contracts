#!/usr/bin/env python3
"""v0.18.196 (Sentry crash reporting, owner 2026-12-02): contract.json#sentry, openapi part 2110, fixtures/sentry_scrub.json,
the CONTRACT.md note and the v0.18.188 note moved word for word to CHANGELOG.md (Rule 21 / Rule 25)."""
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 196), 'version'
s = c['sentry']
assert s['since'] == '0.18.196', 'since'
assert s['options']['sendDefaultPii'] is False and s['options']['tracesSampleRate'] == 0 and 'ALLOWLIST' in s['sent'] and s['allow']['messages'][0] == '[message removed]', 'options'
assert s['roles']['revealRoles'] == ['super', 'support'], 'roles'
assert 'default false' in s['setting'] and 'keep_days' in s['setting'], 'default off + retention'
assert 'houssem' not in json.dumps(c) and 'SENTRY_ORG' in s['server'], 'org by env'
f_ = json.load(open('fixtures/sentry_scrub.json'))
assert len(f_['cases']) >= 25 and f_['exceptions'] and f_['values'], 'scrub cases'
assert set(s['projects']) == {'rider', 'driver', 'admin'}, 'projects'
assert 'de.sentry.io' in s['region'] and 'SENTRY_API_TOKEN' in s['server'], 'server'
for w in ('name', 'phone', 'e-mail', 'address'):
    assert w in s['neverSent'], w
for k, v in s['texts'].items():
    assert set(v) == {'sv', 'fr', 'en'}, k
o = yaml.safe_load(open('openapi.yaml'))
for p in ('/telemetry/sentry-switch', '/admin/sentry/settings', '/admin/sentry/{app}/issues', '/admin/sentry/{app}/issues/{issueId}', '/admin/sentry/views'):
    assert p in o['paths'], p
f = json.load(open('fixtures/sentry_scrub.json'))
assert len(f['cases']) >= 8 and f['user']['out'] == {'id': f['user']['in']['id']}, 'fixture'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and 'contract.json#sentry' in md + open('CHANGELOG.md', encoding='utf-8').read(), 'CONTRACT.md'  # v0.18.205: the v0.18.201 note moved to CHANGELOG.md
assert len(md.splitlines()) <= 1500, 'CONTRACT.md at most 1500 lines'
assert 'v0.18.192 (searching sheet v2' in open('CHANGELOG.md', encoding='utf-8').read(), 'v0.18.192 note moved'
adv = json.load(open('fixtures/sentry_adversarial.json'))
assert len(adv['cases']) >= 30 and all(c['needles'] for c in adv['cases']), 'adversarial'
print('v0.18.196 sentry ok')
