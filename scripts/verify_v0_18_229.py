#!/usr/bin/env python3
# v0.18.229 (P2 step K, owner order 2026-12-16; Fable K0 ruling): Klarna, Revolut Pay and Link as payment methods, each
# behind its own country switch (default OFF) and a server readiness value (all false). Additive: three method values,
# contract.json#appPaymentMethods, the viewer alias (driver and rider trip reads say "card" + appPaymentMethod), the
# version gate, three refusal reasons, the driver texts and the "to prove" list. Fails before v0.18.229, passes here.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 229), 'version 0.18.229 or later'
APP = ['klarna', 'revolut_pay', 'link']

# Method values: requests, paymentOptions, zone lists, admin. Never a tip method.
for m in APP:
    assert m in c['paymentMethods'] and m in c['zonePaymentMethods']['values'], m
assert c['zonePaymentMethods']['values'][:4] == ['cash', 'card', 'apple_pay', 'google_pay'], 'older order kept'
assert c['finish']['paymentMethods']['values'] == c['zonePaymentMethods']['values']

A = c['appPaymentMethods']
assert A['since'] == '0.18.229' and A['methods'] == APP
# Switches: the country standard only, default OFF.
sw = A['switch']
assert sw['document'] == 'country_rules' and sw['key'] == 'appPaymentMethods' and sw['standardOnly'] is True
assert sw['defaults'] == {m: {'enabled': False} for m in APP}
# Stripe on paper vs ready: ready is false everywhere and set only by a server release.
assert A['support'] == {'klarna': {'SE': ['SEK'], 'FR': ['EUR']}, 'revolut_pay': {'FR': ['EUR']}, 'link': {'SE': ['SEK'], 'FR': ['EUR']}}
assert A['ready'] == {'klarna': {'SE': False, 'FR': False}, 'revolut_pay': {'FR': False}, 'link': {'SE': False, 'FR': False}}
assert 'recorded Stripe test-mode run' in A['readiness'] and 'never by an admin' in A['readiness']
# Served rule + version gate.
for w in ('switch is on', 'supported', 'ready', 'cardPayments.on', 'Stripe', 'cash-only', "admin's zone paymentMethods", 'X-Contract-Version', '0.18.229', 'never listed as coming_soon'):
    assert w in A['served'], 'served: ' + w
# Viewer rule: driver and rider reads say card + appPaymentMethod; admin the real id.
v = A['viewers']
assert 'paymentMethod "card"' in v['driver'] and 'appPaymentMethod' in v['driver'] and 'offers' in v['driver'] and 'stream' in v['driver']
assert 'paymentMethod "card"' in v['rider'] and 'appPaymentMethod' in v['rider']
assert 'real id' in v['admin']
# Refusals.
E = A['errors']
assert set(E) == {'payment_method_not_supported_here', 'payment_method_not_ready', 'payment_method_not_for_business'}
for r in E:
    assert E[r].startswith('400 invalid_request'), r
    t = A['errorTexts'][r]
    assert set(t) == {'en', 'sv', 'fr'} and all(x.strip() for x in t.values()), r
assert 'payment_method_not_available' in A['booking'] and 'no Stripe call' in A['booking'] and 'no trip row' in A['booking']
assert 'klarna' in A['business'] and 'payment_method_not_for_business' in A['business'] and 'business_profile_card_only' in A['business']
# Redirect detail reserved for the hold step; cards unchanged.
assert 'nextAction:redirect' in A['redirect'] and 'Reserved for the hold step' in A['redirect'] and 'allow_redirects' in A['redirect']
# Ride rules: the owner's answers (Q-K1..Q-K4) for the later hold step; open parts marked.
rr = A['rideRules']
assert rr['status'].startswith('Owner answers 2026-12-16 (Q-K1..Q-K4')
rc = rr['routeChange']
for w in ('APPROVE AGAIN', 'AUTO-SWITCHES', 'WAITING FOR OWNER CONFIRMATION', 'placed FIRST', 'nothing changes', 'default card for the ride', 'never a choice among several cards', 'switchLimit', 'card-attempt limits', 'routeChangeApproveSeconds is open', 'consent wording', 'is open'):
    assert w in rc, 'routeChange: ' + w
assert rr['routeChangeApproveSeconds'] == 'open — to be set with K2b'
assert 'cannot switch TO klarna or revolut_pay' in rr['switchTo']
assert rr['revolutPayMaxAheadDays'] == 5 and 'booking_too_far' in rr['booked'] and 'limit:5' in rr['booked'] and 'maxAheadDays 5' in rr['booked']
assert 'never a daily retry on Klarna' in rr['aboveHold'] and 'payment_method_id null' in rr['debtRetry']
for part in ('title', 'body'):
    assert set(rr['autoSwitchedToCard'][part]) == {'en', 'sv', 'fr'}
for lang in ('en', 'sv', 'fr'):
    assert all(x in rr['autoSwitchedToCard']['body'][lang] for x in ('{method}', '{card}', '{amount}'))
assert 'never' in A['tips'] and 'TipMethod' in A['tips']
# Uncertain Stripe facts are listed as things to prove, never as facts.
assert len(A['toProve']) >= 5 and all(x.startswith('To prove: ') for x in A['toProve'])
# Driver texts.
d = A['driverTexts']
assert d['paidInAppCollectNothing'] == {'en': 'Paid in the app – collect nothing', 'sv': 'Betalt i appen – ta inte betalt', 'fr': "Payé dans l'app – rien à encaisser"}
assert set(d['paidInAppCollectNothingSub']) == {'en', 'sv', 'fr'}

spec = yaml.safe_load(open('openapi.yaml'))
S, P = spec['components']['schemas'], spec['paths']
assert spec['info']['version'] == c['version']
for m in APP:
    assert m in S['PaymentMethod']['enum'] and m in S['ZonePaymentMethod']['enum'], m
    assert m not in S['TipMethod']['enum'], 'no tips with ' + m
for n in ('TripProjection', 'Offer'):
    ap = S[n]['properties']['appPaymentMethod']
    assert ap['enum'] == APP and 'appPaymentMethod' not in S[n].get('required', []), n
cr = S['CountryRules']['properties']['appPaymentMethods']
assert set(cr['properties']) == set(APP)
assert 'payment_method_not_for_business' in P['/trips']['post']['responses']['400']['description']
assert S['PaymentOption']['properties']['maxAheadDays']['minimum'] == 1 and 'maxAheadDays' not in S['PaymentOption'].get('required', [])
assert 'nextAction:redirect' in P['/trips']['post']['responses']['402']['description']

md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.229 (P2 step K' in md
_k = '\nv0.4.3: owner decision 5, route-change pricing'
assert _k in open('CHANGELOG.md', encoding='utf-8').read() and _k not in md
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.229 P2 step K (Klarna, Revolut Pay, Link behind switches, all not ready): ok')
