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
assert sw['defaults'] == {**{m: {'enabled': False} for m in APP}, 'approveWaitSeconds': 120}
# Stripe on paper vs ready: ready is false everywhere and set only by a server release.
assert A['support'] == {'klarna': {'SE': ['SEK'], 'FR': ['EUR']}, 'revolut_pay': {'FR': ['EUR']}, 'link': {'SE': ['SEK'], 'FR': ['EUR']}}
assert A['ready'] == {'klarna': {'SE': False, 'FR': False}, 'revolut_pay': {'FR': False}, 'link': {'SE': False, 'FR': False}}
assert 'recorded Stripe test-mode run' in A['readiness'] and 'never by an admin' in A['readiness']
# Served rule + version gate.
for w in ('switch is on', 'supported', 'ready', 'cardPayments.on', 'Stripe', 'cash-only', 'X-Contract-Version', '0.18.229', 'never listed as coming_soon'):
    assert w in A['served'], 'served: ' + w
# Viewer rule: driver and rider reads say card + appPaymentMethod; admin the real id.
v = A['viewers']
assert 'paymentMethod "card"' in v['driver'] and 'appPaymentMethod' in v['driver'] and 'offers' in v['driver'] and 'stream' in v['driver']
assert 'paymentMethod "card"' in v['rider'] and 'appPaymentMethod' in v['rider']
assert 'real id' in v['admin']
# Refusals.
E = A['errors']
assert set(E) == {'payment_method_not_supported_here', 'payment_method_not_ready', 'payment_method_not_for_business', 'approve_wait_out_of_range'}
for r in E:
    assert E[r].startswith('400 invalid_request'), r
    t = A['errorTexts'][r]
    assert set(t) == {'en', 'sv', 'fr'} and all(x.strip() for x in t.values()), r
assert 'payment_method_not_available' in A['booking'] and 'no Stripe call' in A['booking'] and 'no trip row' in A['booking']
# Fable K2a rulings: the header decides listing only; Stripe = a card method supported; ready only with the hold step.
assert 'currency not supported, older app' not in A['booking'] and 'not checked at booking' in A['booking'] and 'decides only what is LISTED' in A['served']
assert 'PAYMENT_METHODS_PAUSED' in A['served'] and 'a card method is supported by the server' in A['served']
assert 'only by a release that contains the hold step' in A['readiness']
# Fable K2c ruling: the zone's own paymentMethods list is not a condition for the three; served ones come after the zone's methods.
assert "admin's zone paymentMethods list includes it" not in A['served'] and 'is NOT a condition for these three' in A['served'] and 'after the zone' in A['served'] and '(klarna, revolut_pay, link)' in A['served']
assert 'not in the admin list' not in A['booking'] and 'is not looked at for these three' in A['booking']
assert len(A['openIntegration']) == 3 and A['openIntegration'][0].startswith('Receipts (rider and driver views)') and "P1b's receipt work" in A['openIntegration'][0]
assert 'klarna' in A['business'] and 'payment_method_not_for_business' in A['business'] and 'business_profile_card_only' in A['business']
# Redirect detail reserved for the hold step; cards unchanged.
assert 'nextAction:redirect' in A['redirect'] and 'Reserved for the hold step' in A['redirect'] and 'allow_redirects' in A['redirect']
# Ride rules: one status per rule (decided / open / waiting), owner answers 2026-12-16/17.
rr = A['rideRules']
DEC = ('decided by owner 2026-12-16', 'decided by owner 2026-12-17')
for k in ('routeChange', 'noSavedCard', 'consent', 'approveWait', 'switchTo', 'bookedRevolutPay', 'bookedKlarna', 'aboveHoldKlarna'):
    assert rr[k]['status'] in DEC and rr[k]['rule'], k
for k in ('switchToLink', 'bookedLink', 'aboveHoldRevolutLink'):
    assert rr[k]['status'] == 'open' and rr[k]['rule'], k
assert not any(isinstance(x, dict) and x.get('status') == 'waiting for owner confirmation' for x in rr.values()), 'no waiting item left'
rc = rr['routeChange']['rule']
for w in ('APPROVE AGAIN', 'AUTO-SWITCHES', 'placed FIRST', 'nothing changes', 'default method for the ride', 'never a choice among several cards', 'switchLimit', 'card-attempt limits', 'approveWaitSeconds'):
    assert w in rc, 'routeChange: ' + w
assert 'usable SAVED CARD' in rc and 'wallet token is not a saved card' in rc and 'wallet token' in rr['noSavedCard']['rule']
assert 'NOT changed' in rr['noSavedCard']['rule'] and "treated as card" in rr['consent']['rule'] and 'no extra Terms sentence' in rr['consent']['rule']
assert rr['revolutPayMaxAheadDays'] == 5 and 'limit:5' in rr['bookedRevolutPay']['rule'] and 'maxAheadDays 5' in rr['bookedRevolutPay']['rule']
assert 'never a daily retry on Klarna' in rr['aboveHoldKlarna']['rule'] and 'payment_method_id null' in rr['aboveHoldKlarna']['rule']
for part in ('title', 'body'):
    assert set(rr['autoSwitchedToCard'][part]) == {'en', 'sv', 'fr'}
for lang in ('en', 'sv', 'fr'):
    assert all(x in rr['autoSwitchedToCard']['body'][lang] for x in ('{method}', '{card}', '{amount}'))
# The approval wait: an admin setting beside the switches (owner 2026-12-17), built in step K.
aw = A['approveWait']
assert (aw['key'], aw['default'], aw['min'], aw['max']) == ('appPaymentMethods.approveWaitSeconds', 120, 30, 600)
assert 'audited' in aw['rule'] and 'Editable even while the methods are not ready' in aw['rule'] and 'approve_wait_out_of_range' in aw['rule']
assert A['switch']['defaults']['approveWaitSeconds'] == 120
assert A['servedItem'].startswith('Reserved for the hold step')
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
assert set(cr['properties']) == set(APP) | {'approveWaitSeconds'}
assert (cr['properties']['approveWaitSeconds']['minimum'], cr['properties']['approveWaitSeconds']['maximum'], cr['properties']['approveWaitSeconds']['default']) == (30, 600, 120)
assert 'payment_method_not_for_business' in P['/trips']['post']['responses']['400']['description']
assert S['PaymentOption']['properties']['maxAheadDays']['minimum'] == 1 and 'maxAheadDays' not in S['PaymentOption'].get('required', [])
assert 'nextAction:redirect' in P['/trips']['post']['responses']['402']['description']
st = S['ConfigDraft']['properties']['appPaymentMethodsStatus']
assert set(st['properties']) == set(APP) and all(set(st['properties'][m]['required']) == {'supported', 'ready'} for m in APP)
assert 'appPaymentMethodsStatus' not in S['CountryRules']['properties'], 'read only, never saved'

md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.229 (P2 step K' in md
_k = '\nv0.4.3: owner decision 5, route-change pricing'
assert _k in open('CHANGELOG.md', encoding='utf-8').read() and _k not in md
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
# K-line-up-1 (Fable correction 6-a, merge supervisor plan): #264 is never released as 0.18.227 on its own; its P2b
# sections are released with 0.18.229, so they sit in the 0.18.229 note after one lead-in, word for word; the 0.18.227
# note keeps only steps A and B (as contracts #258 has it).
_n229 = md.split('\nv0.18.229 (P2 step K', 1)[1].split('\n', 1)[0]
_n227 = md.split('\nv0.18.227 (P2 payments', 1)[1].split('\n', 1)[0]
_lead = 'built on the 0.18.227 line, released with 0.18.229:'
assert _lead in _n229, '0.18.229 note: P2b lead-in'
for _p2b in ('**P2b D-5 BUSINESS WORK E-MAIL**', '**P2b D-1 PAYMENT DEFAULTS PER PROFILE**', '**P2b D-V VOUCHER CODE SHEET**',
             '**P2b D-4a DECLINED SHEET**'):
    assert _p2b in _n229.split(_lead, 1)[1], '0.18.229 note names ' + _p2b
    assert _p2b not in _n227, '0.18.227 note no longer names ' + _p2b
assert '**Step A BUSINESS-ALL-METHODS**' in _n227 and '**Step B BOOK-MAX-6-DAYS**' in _n227
print('v0.18.229 P2 step K (Klarna, Revolut Pay, Link behind switches, all not ready): ok')
