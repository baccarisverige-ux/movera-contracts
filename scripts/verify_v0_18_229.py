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
assert 'never on an unknown offer' not in md and 'never for a method off in the current zone' in md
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
