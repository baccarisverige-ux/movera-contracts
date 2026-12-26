#!/usr/bin/env python3
"""v0.18.333: terms never block (owner 2026-12-26). New, changed or old terms stop no booking and no going online; the old
wording is kept. Words only; no field, nothing removed. X-Api-Version 0.5."""
import json, os, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 333), c['version']
L, C = c['legal'], c['content']
for t in ('never stop a rider from booking (now or later)', 'a driver from going online or working', 'in no zone and no country',
          'never refuses with reason terms_not_accepted', 'reaccept is always false and reacceptFrom always null',
          'GET /rider/content and GET /driver/content reaccept is never true', 'Nothing is removed', 'who accepted stay',
          'terms_required', 'cardPayments.consentTexts', 'cardPayments.walletAgreement'):
    assert t in L['block'], t
# The texts point to the rule, and none of them still says that terms stop somebody.
for name, new in (('content.legal', C['legal']), ('legal.read', L['read']), ('legal.accept', L['accept'])):
    assert 'legal.block' in new, name
    assert 'cannot book' not in new and 'cannot go online' not in new and 'Until accepted' not in new, name
# The old wording is kept.
assert 'Until accepted, the rider cannot book and the driver cannot go online.' in C['legalBefore0_18_333']
assert 'the version a person must have accepted' in L['readBefore0_18_333']
assert 'never unblocks a person who did not accept it' in L['acceptBefore0_18_333']
assert 'the next app start (never during a trip) shows the new terms' in L['appsBefore0_18_333']
assert 'Before0_18_NEXT' not in json.dumps(c)
# What is not touched is still there.
assert c['cardPayments']['consentTexts'] and c['cardPayments']['walletAgreement']
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert o['info']['version'] == c['version']
p = o['components']['schemas']['LegalTexts']['properties']
assert 'reaccept' in p and p['reacceptFrom']['description'].startswith('Always null')
for path in ('/account/legal/accept', '/account/terms/accept', '/legal/{country}'):
    assert path in o['paths'], path
md = open('CONTRACT.md', encoding='utf-8').read()
log = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
for v, title in (('333', 'TERMS NEVER BLOCK'), ('332', 'BATCH 1 OF RELEASE LIST 2'), ('331', 'A REVERSED NO-SHOW SAYS'),
                 ('330', 'THE FINISH PREVIEW AFTER A CHANGE OF THE RIDE')):
    assert (md + log).count(f'v0.18.{v} ({title}') == 1, v
assert 'until accepted the rider cannot book and the driver cannot go online' in log
assert 'until accepted the rider cannot book and the driver cannot go online' not in md
for v in ('330', '331', '332'):
    assert os.path.exists(f'scripts/verify_v0_18_{v}.py'), v
print('v0.18.333 terms never block: ok')
