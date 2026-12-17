#!/usr/bin/env python3
# v0.18.227 (P2 payment builder, owner 2026-12-15/16; Rules plan/PAYMENT-3-BUILDERS-2026-12-16.md row P2), amended step by step.
# Step A BUSINESS-ALL-METHODS (owner 2026-12-15 option A): the Business profile pays with every method the zone offers except
# Klarna, INCLUDING pay in car (cash) and the Movera wallet / credit. Replaces the v0.18.223 card-only rule (old text kept as
# cardPayments.businessProfileBefore, Rule 21); reason business_profile_card_only stays listed (older servers may send it).
# Fails before v0.18.227, passes here.
import json, yaml

def _p2b_note(md):
    # K-line-up-1 (Fable correction 6-a): from 0.18.229 the P2b sections sit in the 0.18.229 note ("built on the 0.18.227
    # line, released with 0.18.229:"); in a 0.18.227 tree they are in the 0.18.227 note.
    if '\nv0.18.229 (P2 step K' in md:
        return md.split('\nv0.18.229 (P2 step K', 1)[1].split('\n', 1)[0]
    return md.split('\nv0.18.227 (P2 payments', 1)[1].split('\n', 1)[0]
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

# Step B BOOK-MAX-6-DAYS (owner 2026-12-15 "max 6 days ahead", admin setting; 2026-12-16 answers: no database step, the owner
# moves live zones by hand, an admin may set more than 6 (range 1-365 kept) with a warning line above 6).
R = c['configDefaults']['reservations']
assert R['maxAheadDays'] == 6, 'default book-ahead window is 6 days'
BL = c['bookLater']
assert 'v0.18.227 (owner 2026-12-15, BOOK-MAX-6-DAYS)' in BL['window'] and 'the default of maxAheadDays is 6' in BL['window'] and 'hold' in BL['window']
assert 'Q1: POST /quotes and POST /trips with kind=scheduled refuse' in BL['window'], 'the old window text is kept'
# Fable B review: 6 days covers pickup only where the network gives 7 days; else (or 5 days assumed) the one new hold still happens.
assert "capture_before" in BL['window'] and 'assumes 5 days' in BL['window'] and 'ONE new hold about 1 day before pickup still happens' in BL['window']
assert 'so a ride booked at most 6 days ahead is held until pickup;' not in BL['window']
assert '5 days assumed' in BL['maxAheadSix'] and 'about 4.5 days' in BL['maxAheadSix']
mw = BL['maxAheadWarning']
assert mw['above'] == 6 and mw['text'] == 'Card hold lasts about 7 days; a new hold is placed 1 day before pickup.'
assert 'no migration' in BL['maxAheadSix'] and 'stored value' in BL['maxAheadSix'] and 'already booked' in BL['maxAheadSix']
_spec227 = yaml.safe_load(open('openapi.yaml'))['components']['schemas']
_ma = _spec227['DriverReservations']['properties']['maxAheadDays']
assert (_ma['default'], _ma['minimum'], _ma['maximum']) == (6, 1, 365), 'range 1-365 kept, default 6'
_bl = json.load(open('fixtures/book_later.json'))
assert _bl['defaults']['maxAheadDays'] == 6
_ids = {x['id']: x for x in _bl['plan']}
assert _ids['six_days_ok']['expect'].get('mode') == 'list' and _ids['six_days_plus_one_minute']['expect'] == {'error': 'booking_too_far'}
assert _ids['ninety_days_ok']['settings'].get('maxAheadDays') == 90, 'a zone that stores 90 still books 90 days ahead'
assert json.load(open('fixtures/config/driver_app_config.json'))['reservations']['maxAheadDays'] == 6
_rb = json.load(open('fixtures/config/rider_app_config.json'))['booking']
assert (_rb['maxAheadDays'], _rb['bookingHorizonDays']) == (6, 6)

md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.227 (P2 payments' in md
# Rule 25: the v0.18.223 Fable 2 note moved (P1 moves the v0.18.223 card note, P3 the v0.18.224 note: no two branches move the same text).
_f2 = '\nv0.18.223 Fable 2 payment review (2026-12-14, same version, in PR)'
assert _f2 in open('CHANGELOG.md', encoding='utf-8').read() and _f2 not in md
assert '\nv0.18.224 (airport terminal pickup' in md and '\nv0.18.223 (CARD-APPLEPAY' in md
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.227 P2 steps A (business all methods) + B (book max 6 days): ok')

# P2b D-5 (owner 2026-12-15 pictures 9a-9g; 9g change rule owner 2026-12-16 option a): the Business work e-mail.
# Fails before the P2b commit (no businessReceiptEmail), passes after.
BRE = c['businessReceiptEmail']
assert BRE['since'] == '0.18.227'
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
assert '\nv0.18.227 (P2 payments' in md and 'businessReceiptEmail' in _p2b_note(md)
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.227 P2b D-5 (business work e-mail): ok')

# P2b D-1 (Fable P2 ruling 2026-12-16): the rider's default payment method per profile. Fails before (no key), passes after.
RPD = c['riderPaymentDefaults']
assert RPD['since'] == '0.18.227' and 'migration 0196' in RPD['note'] and 'POST /payment-methods/default is unchanged' in RPD['note']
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
print('v0.18.227 P2b D-1 (per-profile payment defaults): ok')

# P2b D-1 Fable review (2026-12-17): the app writes a fallback back only when the cause is certain; never on unknown.
_fb = c['riderPaymentDefaults']['fallback']
assert 'written back with PUT ONLY when the stored default is a card' in _fb and 'removed or expired' in _fb and 'really read' in _fb
for _never in ('off or coming soon in the current zone', 'could not be read (offer unknown)', 'saved cards could not be read', 'Apple Pay read on an Android phone', 'Google Pay read on an iPhone', "today's single default (no profile default yet)"):
    assert _never in _fb, _never
assert 'one per call' in c['riderPaymentDefaults']['savedCards'] and 'deletes nothing' in c['riderPaymentDefaults']['savedCards']
assert 'never on an unknown offer' not in md and 'never for a method off in the current zone' in md
print('v0.18.227 P2b D-1 review (write-back rules): ok')

# P2b D-1 Fable fix 4 (2026-12-17): the default is the rider's for every zone; only a removed or expired card is written back.
assert "The default is the rider's, for every zone." in c['riderPaymentDefaults']['fallback']
print('v0.18.227 P2b D-1 fix 4 (only a removed or expired card is written back): ok')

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
print('v0.18.227 P2b D-V (vouchersEnabled + voucher texts): ok')

# P2b D-V fix A (Fable 2026-12-17): one word for a voucher in each language, the app's existing one.
_tv = c['promotions']['vouchers']['texts']
assert _tv['title'] == {'en': 'Add voucher code', 'sv': 'Lägg till värdekod', 'fr': 'Saisir un code promotionnel'}
assert _tv['field'] == {'en': 'Voucher code', 'sv': 'Värdekod', 'fr': 'Code promotionnel'}
assert "app's existing word" in c['promotions']['vouchers']['textsNote']
print('v0.18.227 P2b D-V fix A (one voucher word per language): ok')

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
assert 'P2b D-4a DECLINED SHEET' in md.split('\nv0.18.227 (P2 payments', 1)[1].split('\n', 1)[0]
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.227 P2b D-4a (declined sheet + confirming texts): ok')
