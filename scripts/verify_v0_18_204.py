#!/usr/bin/env python3
# v0.18.204 (Fable post-merge review of v0.18.201; owner 2026-12-05): the Sentry test id reaches at most 3 switch answers
# per app; "Send network errors" is super only (contract.json#sentryTest.testCap, sentryTest.netErrors.permission).
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 204), 'version 0.18.204 or later'
t = c['sentryTest']
assert t['testCapPerApp'] == 3
assert 'at most 3' in t['testCap'] and 'resets' in t['testCap'] and 'migration 0159' in t['testCap']
p = t['netErrors']['permission']
assert 'super_only' in p and '403' in p and 'settings.publish' in p
h = t['texts']['adminSentryNetErrorsHelp']
assert set(h) == {'sv', 'fr', 'en'} and all(h.values())
assert h['en'] == 'Each open app may send up to 10 events an hour. During an outage this can use a lot of your Sentry quota. Turn it on to investigate a problem, then turn it off.'
o = yaml.safe_load(open('openapi.yaml'))
assert 'at most 3' in o['components']['schemas']['SentrySwitch']['properties']['testId']['description']
assert 'super_only' in o['paths']['/admin/sentry/settings']['put']['description']
print('v0.18.204 sentry fix-forward ok')
