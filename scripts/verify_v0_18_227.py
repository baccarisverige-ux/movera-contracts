#!/usr/bin/env python3
# v0.18.227 (P2 payment builder, owner 2026-12-15/16; Rules plan/PAYMENT-3-BUILDERS-2026-12-16.md row P2), amended step by step.
# Step A BUSINESS-ALL-METHODS (owner 2026-12-15 option A): the Business profile pays with every method the zone offers except
# Klarna, INCLUDING pay in car (cash) and the Movera wallet / credit. Replaces the v0.18.223 card-only rule (old text kept as
# cardPayments.businessProfileBefore, Rule 21); reason business_profile_card_only stays listed (older servers may send it).
# Fails before v0.18.227, passes here.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 227), 'version 0.18.227 or later'
CP = c['cardPayments']

# A: the new business rule.
bp = CP['businessProfile']
assert bp.startswith('v0.18.227 (owner 2026-12-15 option A, BUSINESS-ALL-METHODS): '), 'businessProfile is the 0.18.227 rule'
for w in ('every payment method the zone offers', 'pay in car (cash)', 'Movera wallet', 'Klarna', 'never offered to the Business profile',
          'rideProfile personal | business (default personal)', 'payment_method_locked', 'exactly as a personal ride',
          'business_profile_card_only is not sent', 'payment-method-refused box'):
    assert w in bp, 'businessProfile: ' + w
assert 'ONLY' not in bp and 'never pay in car' not in bp and 'never the wallet' not in bp, 'no card-only words left'
# The old rule is kept word for word (Rule 21).
bb = CP['businessProfileBefore']
assert bb.startswith('Replaced in v0.18.227 (kept, Rule 21): Fable 2 payment review (2026-12-14): Owner rule: the Business profile is paid by card, Apple Pay or Google Pay ONLY')
assert 'business_profile_card_only' in bb and 'never the wallet' in bb
# The reason code is kept (never removed), marked as not sent any more.
e = CP['errors']['business_profile_card_only']
assert e.startswith('400 invalid_request') and 'not sent from v0.18.227' in e and 'kept for older servers and apps' in e
t = CP['errorTexts']['business_profile_card_only']
assert set(t) >= {'en', 'sv', 'fr'} and all(t.values()), 'texts kept for older servers'
# The card -> cash lock itself stays for every profile; no business-only lock sentence anywhere.
assert 'can NEVER switch to pay in car (cash) from card/Apple Pay/Google Pay' in CP['methodLocked']
assert 'payment_method_locked' in CP['switchMethod'] and 'never from card / apple_pay / google_pay' in CP['switchMethod']
for k in ('methodLocked', 'switchMethod', 'googlePay'):
    assert 'business ride can never switch' not in CP[k], k

spec = yaml.safe_load(open('openapi.yaml'))
S, P = spec['components']['schemas'], spec['paths']
assert spec['info']['version'] == c['version'], 'openapi version'
rp = S['CreateTripRequest']['properties']['rideProfile']
assert rp['enum'] == ['personal', 'business'] and rp['default'] == 'personal' and 'rideProfile' not in S['CreateTripRequest'].get('required', [])
assert 'BUSINESS-ALL-METHODS' in rp['description'] and 'ONLY' not in rp['description'].split('v0.18.227')[-1]
d400 = P['/trips']['post']['responses']['400']['description']
assert 'business_profile_card_only' in d400 and 'not sent from v0.18.227' in d400

md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.227 (P2 payments' in md
# Rule 25: the v0.18.223 Fable 2 note moved (P1 moves the v0.18.223 card note, P3 the v0.18.224 note: no two branches move the same text).
_f2 = '\nv0.18.223 Fable 2 payment review (2026-12-14, same version, in PR)'
assert _f2 in open('CHANGELOG.md', encoding='utf-8').read() and _f2 not in md
assert '\nv0.18.224 (airport terminal pickup' in md and '\nv0.18.223 (CARD-APPLEPAY' in md
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.227 P2 step A business all methods: ok')
