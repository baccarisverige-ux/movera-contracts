#!/usr/bin/env python3
"""Texts follow the language the app shows (contract.json#noticeLanguage.appLanguage). Additive; X-Api-Version 0.5.
Gets its version number, and with it its place in scripts/verify.sh, at the join."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
S = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))['components']['schemas']
n = c['noticeLanguage']; a = n['appLanguage']
assert a['values'] == ['sv', 'fr', 'en']
assert n['rule'].index('appLanguage') < n['rule'].index('account language') < n['rule'].index('language of the country') < n['rule'].index('else en.')
assert a['ruleBefore'].startswith('One language rule') and 'appLanguage' not in a['ruleBefore']
for who in ('Rider', 'Driver'):
    p = S[who]['properties']['appLanguage']
    assert p['type'] == ['string', 'null'] and p['enum'] == ['sv', 'fr', 'en', None] and 'appLanguage' not in S[who]['required']
    u = S[who + 'ProfileUpdate']
    assert 'enum' not in u['properties']['appLanguage'] and 'required' not in u
    assert u['anyOf'] == [{'required': ['expectedVersion']}, {'required': ['appLanguage'], 'maxProperties': 1}]
r = S['SaveCardRequest']
assert r['properties']['setupIntentId']['type'] == 'string' and r['required'] == ['paymentMethodId', 'consent']
assert 'setupIntentId' in c['cardPayments']['consentStored'] and c['cardPayments']['walletAgreement']['storedLanguage']
print('texts follow the language the app shows: ok')
