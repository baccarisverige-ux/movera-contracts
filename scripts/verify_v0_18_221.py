#!/usr/bin/env python3
# v0.18.221 (NETERR-HELD, driver PR Movera-driver-app#754): handled network failures with no answer (connection, timeout)
# while the app is not on screen are held and sent as ONE bucketed summary on resume or before the next front event,
# inside netErrors.rateLimit with its own kind "held"; three fixed texts join sentry.allow.messages
# (contract.json#sentryTest.netErrors.held, fixtures/sentry_net_held.json, openapi part 2290). Fails on main, passes here.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 221), 'version 0.18.221 or later'
ne = c['sentryTest']['netErrors']
H = ne['held']
assert H['since'] == '0.18.221' and H['holdKinds'] == ['connection', 'timeout'] and set(H['holdKinds']) <= set(ne['kinds'])
for k in ('note', 'scope', 'rule', 'summary', 'buckets', 'rateLimit', 'bugLog', 'sendsOnly', 'server', 'admin', 'rider'):
    assert isinstance(H[k], str) and H[k], k
assert 'DRIVER app now' in H['scope'] and 'MAY adopt' in H['scope'] and 'no rider change is required' in H['scope']
assert 'not on screen' in H['rule'] and 'kind server' in H['rule'] and 'no status_code' in H['summary']
assert 'own kind "held"' in H['rateLimit'] and 'NOT dropped' in H['rateLimit']
assert 'never to Sentry' in H['bugLog'] and 'ALLOWED_MESSAGES' in H['server']
MSG = H['messages']
assert list(MSG) == ['1-9', '10-99', '100+'] and all(v == 'Network errors held in background: ' + k for k, v in MSG.items())
allow = c['sentry']['allow']['messages']
assert all(m in allow for m in MSG.values()) and len(allow) == len(set(allow)), 'allowlist'
assert all(v in allow for v in ne['kinds'].values()) and allow[0] == '[message removed]'
sw = yaml.safe_load(open('openapi.yaml'))['components']['schemas']['SentrySwitch']['properties']['netErrors']
assert 'netErrors.held' in sw['description'] and sw['type'] == 'boolean'

# Reference: the driver app's rule (lib/core/logging/sentry_extras.dart @0af2628).
def bucket(n): return MSG['100+'] if n >= 100 else MSG['10-99'] if n >= 10 else MSG['1-9']
class App:
    def __init__(self):
        self.last, self.sent, self.held, self.held_route, self.out = {}, [], 0, None, []
    def allow(self, kind, t):
        if kind in self.last and t - self.last[kind] < 300: return False
        self.sent = [s for s in self.sent if t - s < 3600]
        if len(self.sent) >= 10: return False
        self.last[kind] = t; self.sent.append(t)
        return True
    def flush(self, t):
        if self.held == 0 or not self.allow('held', t): return
        self.out.append({'message': bucket(self.held), 'breadcrumbRoute': self.held_route, 'count': self.held})
        self.held, self.held_route = 0, None
    def failure(self, t, state, kind, route):
        if kind in H['holdKinds'] and state == 'background':
            self.held += 1; self.held_route = route
            return
        if state == 'front': self.flush(t)
        if self.allow(kind, t): self.out.append({'message': ne['kinds'][kind]})
fx = json.load(open('fixtures/sentry_net_held.json'))
for b in fx['buckets']:
    assert bucket(b['count']) == b['message'], b
for case in fx['cases']:
    steps = case['steps']
    if 'generate' in case:
        g = case['generate']
        steps = [{'t': i * g['every'], 'state': g['state'], 'kind': g['kind'], 'route': g['route']} for i in range(g['count'])] + [{'t': g['resumeAt'], 'resume': True}]
    app = App()
    for s in steps:
        if s.get('resume'): app.flush(s['t'])
        else: app.failure(s['t'], s['state'], s['kind'], s['route'])
    assert len(app.out) == len(case['expect']), (case['name'], app.out)
    for got, want in zip(app.out, case['expect']):
        for k, v in want.items():
            assert got.get(k) == v, (case['name'], k, got)
    assert all('status' not in o for o in app.out)
assert {c_['name'] for c_ in fx['cases']} >= {'locked_phone_storm_then_resume', 'server_error_in_background_still_sent', 'summary_over_limit_keeps_counting'}
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.221 (network errors held in the background' in md + open('CHANGELOG.md', encoding='utf-8').read()
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('verify_v0_18_221: network errors held in the background ok')
