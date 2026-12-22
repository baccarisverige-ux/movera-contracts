#!/usr/bin/env python3
# v0.18.229 (P2b payment screens D-5, D-1, D-V, D-4a; owner 2026-12-15/16/17, Fable rulings 2026-12-16/17; Rules
# plan/PAYMENT-3-BUILDERS-2026-12-16.md row P2b). Built on the 0.18.227 line and released with 0.18.229 (0.18.228 is
# Release 3, contracts #259). These checks moved here from verify_v0_18_227.py; nothing in them was loosened.
# Fails before v0.18.229, passes here.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 229), 'version 0.18.229 or later'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version'])

def _p2b_note(md):
    md += open('CHANGELOG.md', encoding='utf-8').read()  # v0.18.236 moved the note to CHANGELOG.md
    return md.split('\nv0.18.229 (P2b payment screens', 1)[1].split('\n', 1)[0]

# The 0.18.227 note keeps only steps A and B (as contracts main has it); the P2b sections sit in the 0.18.229 note.
_n227 = md.split('\nv0.18.227 (P2 payments', 1)[1].split('\n', 1)[0]
_lead = 'built on the 0.18.227 line, released with 0.18.229'
assert _lead in _p2b_note(md), '0.18.229 note: P2b lead-in'
for _p2b in ('**P2b D-5 BUSINESS WORK E-MAIL**', '**P2b D-1 PAYMENT DEFAULTS PER PROFILE**', '**P2b D-V VOUCHER CODE SHEET**', '**P2b D-4a DECLINED SHEET**'):
    assert _p2b in _p2b_note(md), '0.18.229 note names ' + _p2b
    assert _p2b not in _n227, '0.18.227 note no longer names ' + _p2b
assert '**Step A BUSINESS-ALL-METHODS**' in _n227 and '**Step B BOOK-MAX-6-DAYS**' in _n227
# Rule 25: the v0.4.4 note moved to CHANGELOG.md word for word.
_k = '\nv0.4.4: owner decision 6, after-cancel reason'
assert _k in open('CHANGELOG.md', encoding='utf-8').read() and _k not in md

# P2b D-5 (owner 2026-12-15 pictures 9a-9g; 9g change rule owner 2026-12-16 option a): the Business work e-mail.
# Fails before the P2b commit (no businessReceiptEmail), passes after.
BRE = c['businessReceiptEmail']
assert BRE['since'] == '0.18.229'
_n = BRE['numbers']
assert (_n['codeLength'], _n['expiresSeconds'], _n['resendAfterSeconds'], _n['maxWrongTries'], _n['sentPerHour'], _n['startsPerHour'], _n['maxLength']) == (6, 600, 60, 5, 3, 10, 200)
assert 'for the rider AND for the address' in _n['note'] and 'carry over' in _n['note']
for _r in ('otp_resend_too_soon', 'otp_too_many_attempts', 'change_too_many', 'invalid_email'):
    assert _r in BRE['start'], _r
for _r in ('invalid_email_challenge', 'invalid_otp_code', 'otp_expired', 'otp_too_many_attempts'):
    assert _r in BRE['verify'], _r
for _r in ('otp_expired', 'rate_limited'):
    assert _r in c['errors']['codes'], 'only existing error codes'
assert 'option a' in BRE['change'] and 'taps the verified row' in BRE['change'] and 'No DELETE route' in BRE['change']
assert 'businessReceiptAddressForRider' in BRE['hook'] and 'pending code is never an address' in BRE['hook']
assert 'never written to logs' in BRE['privacy'] and 'erasure' in BRE['privacy']
assert BRE['apps']['driver'].startswith('Not affected')
_tr = BRE['texts']['rider']
assert len(_tr) == 20 and all(set(v) == {'en', 'sv', 'fr'} and all(v.values()) for v in _tr.values())
assert _tr['workEmailAddHint']['en'] == 'Add work e-mail to get receipts' and _tr['workEmailTitle']['sv'] == 'Jobbmejl'
assert BRE['texts']['admin']['workEmail'] == {'en': 'Work e-mail', 'fr': 'E-mail professionnel', 'sv': 'Jobbmejl'}
_spec227b = yaml.safe_load(open('openapi.yaml'))
_pp = _spec227b['paths']
assert set(_pp['/rider/business-receipt-email']) == {'get'} and set(_pp['/admin/riders/{riderId}/business-receipt-email']) == {'get'}
assert '202' in _pp['/rider/business-receipt-email/start']['post']['responses']
assert _pp['/admin/riders/{riderId}/business-receipt-email']['get']['x-permission'] == 'riders.read'
_ss = _spec227b['components']['schemas']
assert _ss['WorkEmailStart']['properties']['delivery']['enum'] == ['sent', 'pending_provider']
assert _ss['WorkEmailState']['required'] == ['verified', 'pending']
assert 'businessReceiptEmail' in _p2b_note(md)
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.229 P2b D-5 (business work e-mail): ok')

# P2b D-1 (Fable P2 ruling 2026-12-16): the rider's default payment method per profile. Fails before (no key), passes after.
RPD = c['riderPaymentDefaults']
assert RPD['since'] == '0.18.229' and 'migration 0196' in RPD['note'] and 'POST /payment-methods/default is unchanged' in RPD['note']
assert 'personal' in RPD['read'] and 'business' in RPD['read'] and '404' in RPD['read']
for _r in ('payment_method_off', 'payment_method_coming_soon', 'payment_method_not_available', 'card_not_found', 'never a leak', 'not expired'):
    assert _r in RPD['write'], _r
assert 'Apple Pay (iOS) or Google Pay (Android)' in RPD['fallback'] and 'else Pay in car' in RPD['fallback'] and 'written back with PUT ONLY' in RPD['fallback']
assert 'riders.read' in RPD['admin'] and 'zone_out_of_scope' in RPD['admin'] and 'no card id' in RPD['admin']
assert RPD['erasure'] and 'D-3' in RPD['savedCards']
for _k, _v in RPD['texts']['admin'].items():
    assert set(_v) == {'en', 'sv', 'fr'} and all(_v.values()), _k
_spec227d = yaml.safe_load(open('openapi.yaml'))
_pd = _spec227d['paths']
assert set(_pd['/rider/payment-defaults']) == {'get', 'put'} and set(_pd['/admin/riders/{riderId}/payment-defaults']) == {'get'}
assert _pd['/admin/riders/{riderId}/payment-defaults']['get']['x-permission'] == 'riders.read'
_sd = _spec227d['components']['schemas']
assert _sd['PaymentDefaultCommand']['properties']['profile']['enum'] == ['personal', 'business']
assert _sd['RiderPaymentDefaults']['required'] == ['personal', 'business']
assert 'riderPaymentDefaults' in _p2b_note(md)
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.229 P2b D-1 (per-profile payment defaults): ok')

# P2b D-1 Fable review (2026-12-17): the app writes a fallback back only when the cause is certain; never on unknown.
_fb = c['riderPaymentDefaults']['fallback']
assert 'written back with PUT ONLY when the stored default is a card' in _fb and 'removed or expired' in _fb and 'really read' in _fb
for _never in ('off or coming soon in the current zone', 'could not be read (offer unknown)', 'saved cards could not be read', 'Apple Pay read on an Android phone', 'Google Pay read on an iPhone', "today's single default (no profile default yet)"):
    assert _never in _fb, _never
assert 'one per call' in c['riderPaymentDefaults']['savedCards'] and 'deletes nothing' in c['riderPaymentDefaults']['savedCards']
assert 'never on an unknown offer' not in md and 'never for a method off in the current zone' in md + _p2b_note(md)
print('v0.18.229 P2b D-1 review (write-back rules): ok')

# P2b D-1 Fable fix 4 (2026-12-17): the default is the rider's for every zone; only a removed or expired card is written back.
assert "The default is the rider's, for every zone." in c['riderPaymentDefaults']['fallback']
print('v0.18.229 P2b D-1 fix 4 (only a removed or expired card is written back): ok')

# P2b D-V (owner 2026-12-17): RiderAppConfig.vouchersEnabled + the voucher sheet texts.
_vv = c['promotions']['vouchers']
assert 'RiderAppConfig.vouchersEnabled' in _vv['riderConfig'] and 'absent = false' in _vv['riderConfig']
assert 'same function as POST /rider/vouchers/redeem' in _vv['riderConfig'] and 'promotionsEnabled' in _vv['riderConfig']
assert 'next GET /rider/config' in _vv['riderConfig'] and 'One more database read' in _vv['riderConfig'] and 'Driver config: no field' in _vv['riderConfig']
assert list(_vv['texts']) == ['title', 'field', 'add', 'success', 'voucher_invalid', 'voucher_expired', 'voucher_used', 'network']
for _k, _t in _vv['texts'].items():
    assert set(_t) == {'en', 'sv', 'fr'} and all(_t.values()), _k
assert all('{amount}' in _x for _x in _vv['texts']['success'].values())
assert 'alreadyRedeemed true credits nothing' in _vv['textsNote'] and 'voucher_used' in _vv['textsNote']
assert 'Owner 2026-12-17 (P2b D-V)' in c['promotions']['wiring']['vouchersLaunch'] and 'nothing new is built for vouchers' in c['promotions']['wiring']['vouchersLaunch']
_s227v = yaml.safe_load(open('openapi.yaml'))['components']['schemas']['RiderAppConfig']['properties']
assert _s227v['vouchersEnabled']['type'] == 'boolean'
assert 'P2b D-V VOUCHER CODE SHEET' in _p2b_note(md)
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.229 P2b D-V (vouchersEnabled + voucher texts): ok')

# P2b D-V fix A (Fable 2026-12-17): one word for a voucher in each language, the app's existing one.
_tv = c['promotions']['vouchers']['texts']
assert _tv['title'] == {'en': 'Add voucher code', 'sv': 'Lägg till värdekod', 'fr': 'Saisir un code promotionnel'}
assert _tv['field'] == {'en': 'Voucher code', 'sv': 'Värdekod', 'fr': 'Code promotionnel'}
assert "app's existing word" in c['promotions']['vouchers']['textsNote']
print('v0.18.229 P2b D-V fix A (one voucher word per language): ok')

# P2b D-4a (Fable 2026-12-17): the declined sheet + the Confirming-your-ride title.
_ds = c['cardPayments']['declinedSheet']
assert list(c['cardPayments']).index('declinedSheet') == list(c['cardPayments']).index('errorTextsRule') + 1
assert list(_ds['texts']) == ['title', 'body', 'change', 'close', 'confirming']
for _k, _t in _ds['texts'].items():
    assert set(_t) == {'en', 'sv', 'fr'} and all(_t.values()), _k
assert all(_x.startswith('{card} ') for _x in _ds['texts']['body'].values())
assert _ds['texts']['title']['en'] == 'Try another payment method' and _ds['texts']['confirming']['en'] == 'Confirming your ride'
assert 'payment_declined' in _ds['note'] and 'payment_action_required' in _ds['note'] and 'not affected' in _ds['note']
assert 'card_attempts_blocked' in _ds['note'] and 'pay-in-car or wallet-only booking is shown as before' in _ds['note']
assert 'P2b D-4a DECLINED SHEET' in _p2b_note(md)
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.229 P2b D-4a (declined sheet + confirming texts): ok')

# ---- P2 step K (#265), stacked on P2b ----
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
# K-line-up-1 (Fable correction 6-a) as lined up on contracts main v0.18.228 (2026-12-19): the P2b sections are released
# with 0.18.229 in their own "v0.18.229 (P2b payment screens" note (checked at the top of this file), word for word; the
# K note no longer carries them and the 0.18.227 note keeps only steps A and B. Rule 25: the v0.5.0 note moved to
# CHANGELOG.md word for word (main moved v0.4.3 in v0.18.228).
_n229 = md.split('\nv0.18.229 (P2 step K', 1)[1].split('\n', 1)[0]
_n227 = md.split('\nv0.18.227 (P2 payments', 1)[1].split('\n', 1)[0]
for _p2b in ('**P2b D-5 BUSINESS WORK E-MAIL**', '**P2b D-1 PAYMENT DEFAULTS PER PROFILE**', '**P2b D-V VOUCHER CODE SHEET**',
             '**P2b D-4a DECLINED SHEET**'):
    assert _p2b not in _n229 and _p2b not in _n227, 'P2b sections only in the P2b note: ' + _p2b
assert '**Step A BUSINESS-ALL-METHODS**' in _n227 and '**Step B BOOK-MAX-6-DAYS**' in _n227
_k050 = '\nv0.5.0 (additive, the first version of the `movera-contracts` repository'
assert _k050 in open('CHANGELOG.md', encoding='utf-8').read() and _k050 not in md
print('v0.18.229 P2 step K (Klarna, Revolut Pay, Link behind switches, all not ready): ok')

# WALLET AGREEMENT OFF (owner 2026-12-18 "No need for this agreement" / "just TURN IT OFF"; Fable 10.H-2 corrected).
# Fails before this commit (no required key), passes after. Nothing of v0.18.226 is removed.
_wa = c['cardPayments']['walletAgreement']
assert _wa['required'] is False, 'walletAgreement.required defaults to false'
assert list(_wa).index('required') == list(_wa).index('rule') + 1 and list(_wa).index('requiredNote') == list(_wa).index('required') + 1
for _w in ('TURNED OFF', 'only when required is true', 'never refused', 'no agreement sheet', 'Terms', 'Nothing is removed', 'no migration', 'required true brings the rule back'):
    assert _w in _wa['requiredNote'], 'requiredNote: ' + _w
for _k in ('since', 'version', 'texts', 'sheet', 'served', 'rule', 'offSession', 'errorTexts', 'server'):
    assert _k in _wa, 'walletAgreement.' + _k + ' stays'
assert _wa['since'] == '0.18.226' and 'wallet_agreement_required' in _wa['rule'] and 'wallet_agreement_outdated' in _wa['rule']
_sw = yaml.safe_load(open('openapi.yaml'))
assert set(_sw['paths']['/rider/wallet-agreement']) == {'get'}, 'route stays'
assert 'walletAgreement.requiredNote' in _sw['paths']['/rider/wallet-agreement']['get']['description']
assert 'never refused when missing' in _sw['components']['schemas']['WalletAgreementAccept']['description']
for _n in ('CreateTripRequest', 'UpdateTripRequest'):
    assert 'never refused when missing' in _sw['components']['schemas'][_n]['properties']['walletAgreement']['description'], _n
    assert 'walletAgreement' not in _sw['components']['schemas'][_n].get('required', []), _n
md = open('CONTRACT.md', encoding='utf-8').read()
assert '**WALLET AGREEMENT OFF**' in md.split('\nv0.18.229 (P2 step K', 1)[1].split('\n', 1)[0]
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.229 wallet agreement off (required false, nothing removed): ok')

# WALLET SHEET LABEL (owner 2026-12-17 Q-C, 2026-12-18 Q-E approved words, Q-F accepted). Fails before this commit.
_wsh = c['cardPayments']['walletSheet']
assert list(c['cardPayments']).index('walletSheet') == list(c['cardPayments']).index('walletAgreement') + 1
assert _wsh['since'] == '0.18.229'
assert _wsh['label'] == {'en': 'Movera ride (estimate)', 'sv': 'Movera-resa (uppskattat pris)', 'fr': 'Course Movera (estimation)'}
assert 'never the hold' in _wsh['amount'] and 'RIDE PRICE' in _wsh['note'] and 'Q-F' in _wsh['note'] and 'Google Pay stays' in _wsh['note']
md = open('CONTRACT.md', encoding='utf-8').read()
assert '**WALLET SHEET LABEL**' in md.split('\nv0.18.229 (P2 step K', 1)[1].split('\n', 1)[0]
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.229 wallet sheet estimate label: ok')

# WALLET PUBLISHABLE KEY (Fable P2 2026-12-17 B2): optional publishableKey on GET /rider/wallet-agreement. Fails before.
_wa = c['cardPayments']['walletAgreement']
assert list(_wa).index('publishableKey') == list(_wa).index('served') + 1
for _w in ('optional', 'PUBLIC', 'before the booking exists', 'Absent', 'never a secret key'):
    assert _w in _wa['publishableKey'], 'publishableKey: ' + _w
_wt = yaml.safe_load(open('openapi.yaml'))['components']['schemas']['WalletAgreementText']
assert _wt['properties']['publishableKey']['type'] == 'string' and 'publishableKey' not in _wt['required']
assert _wt['required'] == ['version', 'text', 'accepted'], 'older fields unchanged'
md = open('CONTRACT.md', encoding='utf-8').read()
assert '**WALLET PUBLISHABLE KEY**' in md.split('\nv0.18.229 (P2 step K', 1)[1].split('\n', 1)[0]
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.229 wallet publishableKey (optional): ok')
