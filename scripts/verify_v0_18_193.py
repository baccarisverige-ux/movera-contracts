#!/usr/bin/env python3
"""v0.18.193 (job 0.18.187, diagnostic trace, the bug log; owner 2026-11-29; renumbered 2026-12-01): contract.json#diagnosticTrace, openapi part 2080,
fixtures/diagnostic_trace.json, the CONTRACT.md note and the v0.18.186 note moved word for word to CHANGELOG.md
(Rule 21 / Rule 25). Run by scripts/verify.sh from the repository root (own file, Rule 25)."""
import json, re, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 193), 'version'
d = c['diagnosticTrace']
assert d['since'] == '0.18.193' and d['bufferSize'] == 300 and d['suspiciousResumeMs'] == 5000, 'numbers'
for a in ('app', 'screen', 'action', 'online', 'sound', 'push', 'realtime', 'ride', 'net', 'perm'):
    assert a in d['areas'], a
for n in ('quote', 'book', 'search', 'offer_shown', 'accept', 'decline', 'arrived', 'pin', 'start', 'stop', 'end', 'pay_in_car', 'rating', 'cancel', 'upgrade', 'raise_price', 'no_show', 'scheduled'):
    assert n in d['areas']['ride'], n
assert set(d['triggers']) == {'error', 'suspicious', 'switch'}, 'triggers'
assert 'No names, phone numbers, e-mails, free text' in d['privacy'] and 'coordinates' in d['privacy'], 'privacy'
assert 'trace_summary' in d['server'] and 'keepDays (1-30, default 30)' in d['server'] and 'enabled (the master switch, default true), apps { driver, rider, admin }' in d['server'], 'server'
for k, v in d['texts'].items():
    assert set(v) == {'sv', 'fr', 'en'}, k
o = yaml.safe_load(open('openapi.yaml'))
for p in ('/telemetry/traces', '/telemetry/trace-switch', '/admin/traces', '/admin/traces/{traceId}', '/admin/traces/settings', '/admin/traces/switches/{actor}/{subjectId}'):
    assert p in o['paths'], p
assert o['components']['schemas']['TelemetryTrace']['properties']['events']['maxItems'] == 300
f = json.load(open('fixtures/diagnostic_trace.json'))
assert len(f['cases']) >= 8 and len(f['suspicious']) >= 4, 'fixture'
tok = re.compile(d['tokenPattern'])
for case in f['cases']:
    if case['out']:
        for v in case['out']['f'].values():
            assert isinstance(v, (bool, int)) or tok.fullmatch(v), v
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
assert d['note'] in md + ch, 'note'
assert md.count('\n') <= 1500, 'CONTRACT.md at most 1500 lines'
assert '\nv0.18.186 (' in ch and '\nv0.18.186 (' not in md, 'v0.18.186 note in CHANGELOG.md only'
assert d['areas']['error'] == ['window_error', 'unhandled_rejection', 'render_error', 'api_error'], 'admin error area'
assert 'app = admin' in d['admin_panel'] and 'never its message or stack' in d['admin_panel'], 'admin panel'
assert 'admin' in o['components']['schemas']['TelemetryTrace']['properties']['app']['enum'], 'admin app'
assert 'Rider app | Driver app | Admin panel' in d['separation'] and 'errorId' in d['separation'], 'separation'
assert set(o['components']['schemas']['AdminTraceSettings']['properties']['apps']['properties']) == {'driver', 'rider', 'admin'}, 'per-app switch'
print('v0.18.193 diagnosticTrace ok')
# Owner 2026-12-01: one privacy sentence about the bug log, every country and language.
_LOG = {'sv': 'Vi sparar anonyma tekniska loggar i upp till 30 dagar för att hitta och rätta fel.',
        'fr': 'Nous conservons des journaux techniques anonymes pendant 30 jours au maximum pour trouver et corriger les bugs.',
        'en': 'We save anonymous technical logs for up to 30 days to find and fix bugs.'}
for _cc in c['legal']['defaults']:
    for _l, _s in _LOG.items():
        assert _s in c['legal']['defaults'][_cc]['privacy']['text'][_l], 'privacy log sentence ' + _cc + ' ' + _l
print('v0.18.193 privacy log sentence ok')
