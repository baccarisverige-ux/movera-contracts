#!/usr/bin/env python3
# v0.18.213 DRAFT (rider promotions + wallet vouchers; Lane B job 2, Rules plan/PROMOTIONS-STEPS-S2.md a2): one automatic
# discount per ride (promotion or invite credit, never stacked), Movera pays (driver earns the full fare, credited the
# discount), fraud limits required, holds, price lock, enrolment, look defaults black / #2563EB, CountryRules.promotions
# .enabled per country document, default false; vouchers credit the rider wallet (owner 2026-12-09), never a ride
# discount (contract.json#promotions, fixtures/promotions.json, openapi part 2270). Fails on main, passes here.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 213), 'version 0.18.213 or later'
P = c['promotions']
assert P['since'] == '0.18.213'
for k in ('note', 'setting', 'quote', 'priceLock', 'counting', 'enrolment', 'designs', 'dates', 'deletion', 'server', 'admin', 'rider', 'driver', 'receipt'):
    assert isinstance(P[k], str) and P[k], k
E = P['engine']
assert E['oneDiscount'] is True and E['order'] == ['best_saving', 'ends_soonest', 'oldest'] and E['kinds'] == ['percent']
assert E['sources'] == ['promotion', 'invite'] and E['rounding'] == 'half_up_once_minor_units'
rider_lines = set(c['fareLines']['rider'])
assert set(E['discountableLines']) <= rider_lines
for fee in ('pickup_fee', 'app_fee', 'cancel_fee', 'reservation_fee', 'outstanding_fee', 'rider_raise', 'extras', 'airport'):
    assert fee not in E['discountableLines'], fee
assert P['paidBy'] == 'movera' and 'full fare' in P['driver'] and 'movera_credit' in P['driver']
H = P['texts']
assert 'betterOfferHint' not in H and 'voucherWins' not in P and 'voucherStatus' not in P, 'owner 2026-12-09: no voucher in rides'
assert set(H['ended']) == {'en', 'sv', 'fr'} and H['ended']['en'] == 'This offer has ended'
F = P['fraud']
assert F['required'] == ['capMinor', 'ridesPerRider', 'budgetMinor'] and F['refused'] == ['shared_phone', 'shared_account', 'shared_device']
assert 'everyone' in F['everyoneNeedsBudget'] and 'minDistanceMeters' in F['minDistance']
L = P['look']
assert (L['bandColour'], L['tagColour'], L['textContrastMin']) == ('#000000', '#2563EB', 4.5)
assert c['configDefaults']['promotions'] == {'enabled': False}, 'default OFF in every country document'
R = P['roles']
assert R == {'draft': 'riders.promotions', 'senior': 'riders.promotions.start', 'look': 'riders.promotions.look'}
for p in R.values():
    assert p in c['adminPermissions']['values'], p
assert P['vouchers']['codePattern'] == '^[A-Z0-9-]{4,24}$' and 'case' in P['vouchers']['unique'] and 'CREDITED to the rider wallet' in P['vouchers']['note']
assert 'never a ride discount' in P['vouchers']['note'] and 'Idempotent per rider + code' in P['vouchers']['redeem']
for reason in P['reasons']:
    assert reason in c['errors']['reason'], reason
assert {'fraud_limits_required', 'everyone_needs_budget', 'voucher_code_taken', 'three_languages_required', 'design_media_id_only', 'promotions_setting_invalid', 'voucher_invalid', 'voucher_used', 'voucher_expired'} <= set(P['reasons'])

fx = json.load(open('fixtures/promotions.json'))
def pct(base, p): return (base * p + 50) // 100
def disc_base(lines): return sum(l['amountMinor'] for l in lines if l['code'] in E['discountableLines'])
def amount(o, q):
    if o.get('categoryIds') and q['categoryId'] not in o['categoryIds']: return None
    b = disc_base(q['fareLines'])
    if b < o.get('minFareMinor', 0) or q['distanceMeters'] < o.get('minDistanceMeters', 0): return None
    a = min(o['capMinor'], pct(b, o['percentOff']), b)
    return a if a > 0 else None
def pick(case):
    q = case['quote']
    if not case.get('enabled', True): return None
    fits = [(amount(o, q), o) for o in case.get('promotions', [])]
    fits = sorted([(a, o) for a, o in fits if a], key=lambda t: (-t[0], t[1]['endsAt'], t[1]['createdAt'], t[1]['id']))
    return {'source': 'promotion', 'id': fits[0][1]['id'], 'amountMinor': fits[0][0]} if fits else None
assert len(fx['quotes']) >= 6
for case in fx['quotes']:
    assert 'voucher' not in case
    assert pick(case) == case['expect']['appliedDiscount'], (case['name'], pick(case))
names = {x['name'] for x in fx['quotes']}
assert {'best_promotion', 'switch_off_country', 'tie_soonest_then_oldest', 'never_on_fees', 'min_fare_and_distance', 'rounding_half_up_once'} <= names
# Wallet voucher reference: idempotent per rider + code, total uses / budget, expiry, unknown.
vr = fx['voucherRedeem']; V = vr['voucher']; used = {}; paid = 0
for st in vr['steps']:
    code = st['code'].strip().upper(); r = st['rider']
    if code != V['code']: got = {'error': 'voucher_invalid'}
    elif r in used: got = {'creditedMinor': V['amountMinor'], 'alreadyRedeemed': True, 'balanceMinor': used[r]}
    elif st['at'] >= V['endsAt']: got = {'error': 'voucher_expired'}
    elif len(used) >= V['maxUsesTotal'] or paid + V['amountMinor'] > V['budgetMinor']: got = {'error': 'voucher_used'}
    else:
        used[r] = V['amountMinor']; paid += V['amountMinor']
        got = {'creditedMinor': V['amountMinor'], 'alreadyRedeemed': False, 'balanceMinor': used[r]}
    assert got == st['expect'], (st, got)
lk = fx['lockedTrip']
assert min(lk['lock']['capMinor'], pct(lk['changedBaseMinor'], lk['lock']['percentOff'])) == lk['expectCountedMinor']
assert fx['pausedPromotion']['paidMinor'] + fx['pausedPromotion']['heldMinor'] >= fx['pausedPromotion']['budgetMinor'] and fx['pausedPromotion']['status'] == 'paused'
sw = fx['perCountrySwitch']
assert sw == {'SE': False, 'FR': True}

spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']
ad = S['AppliedDiscount']
assert ad['required'] == ['source', 'id', 'amount', 'percentOff', 'paidBy'] and ad['properties']['paidBy']['enum'] == ['movera']
assert ad['properties']['source']['enum'] == ['promotion', 'invite']
q = S['Quote']['properties']
assert 'appliedDiscount' in q and 'appliedDiscount' not in S['Quote'].get('required', [])
assert 'betterOfferHint' not in q and 'voucherStatus' not in q and 'voucherCode' not in S['QuoteRequest']['properties']
fs = S['FareLine']['properties']['source']
assert fs['required'] == ['type', 'id'] and 'source' not in S['FareLine']['required']
rr = S['VoucherRedeemResult']
assert rr['required'] == ['voucherId', 'code', 'credited', 'balance', 'redeemedAt', 'alreadyRedeemed']
assert S['VoucherRedeemCommand']['required'] == ['code'] and S['VoucherCreate']['required'][4:7] == ['amountMinor', 'maxUsesTotal', 'budgetMinor']
cr = S['CountryRules']['properties']['promotions']
st = S[cr['$ref'].split('/')[-1]]
assert st['properties']['enabled']['default'] is False and st['required'] == ['enabled'] and st['additionalProperties'] is False
pc = S['PromotionCreate']
for k in F['required']:
    assert k in pc['required'], k
assert pc['properties']['bandColour']['default'] == '#000000' and pc['properties']['tagColour']['default'] == '#2563EB'
d = S['PromotionDesignInput']
assert d['required'] == ['mediaId'] and d['additionalProperties'] is False and 'url' not in d['properties']
paths = spec['paths']
for p, m in (('/admin/promotions', 'post'), ('/admin/promotions/{promotionId}/start', 'post'), ('/admin/promotions/{promotionId}/pause', 'post'),
             ('/admin/promotions/{promotionId}/end', 'post'), ('/admin/promotions/{promotionId}/budget', 'put'), ('/admin/promotions/{promotionId}/results', 'get'),
             ('/admin/promotions/cost', 'get'), ('/admin/vouchers', 'post'), ('/admin/vouchers', 'get'), ('/promotions/mine', 'get'), ('/rider/vouchers/redeem', 'post')):
    assert m in paths[p], (p, m)
assert paths['/promotions/mine']['get']['x-actor'] == ['rider'] and paths['/rider/vouchers/redeem']['post']['x-actor'] == ['rider']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and 'v0.18.213 (rider promotions' in md and 'betterOfferHint' not in md.split('\nv0.18.205')[0]
assert [p['name'] for p in paths['/admin/vouchers']['get']['parameters'][:4]] == ['country', 'status', 'cursor', 'limit'] and S['VoucherPage']['required'] == ['items', 'nextCursor']
print('verify_v0_18_213: promotions ok')
# Owner D4 / D6 (restack on v0.18.209): promotions use the wallet-first order and the weekly cap.
assert 'WALLET is used FIRST' in c['promotions']['walletFirst'] and 'weeklyCapPerDriver' in c['promotions']['walletFirst'] and 'WALLET is used FIRST' in c['moveraCredit']['order']
print('verify_v0_18_213: wallet first + weekly cap ok')
