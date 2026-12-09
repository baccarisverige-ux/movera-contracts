#!/usr/bin/env python3
# v0.18.213 DRAFT (rider promotions + vouchers; Lane B job 2, Rules plan/PROMOTIONS-STEPS-S2.md a2): one discount per ride
# (promotion, voucher or invite credit, never stacked), a typed voucher always wins (betterOfferHint when a promotion
# would save more), Movera pays (driver earns the full fare, credited the discount), fraud limits required, holds,
# price lock, enrolment, look defaults black / #2563EB, CountryRules.promotions.enabled per country document, default
# false (contract.json#promotions, fixtures/promotions.json, openapi part 2270). Fails on main, passes here.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 213), 'version 0.18.213 or later'
P = c['promotions']
assert P['since'] == '0.18.213'
for k in ('note', 'setting', 'quote', 'voucherWins', 'priceLock', 'counting', 'enrolment', 'designs', 'dates', 'deletion', 'server', 'admin', 'rider', 'driver', 'receipt'):
    assert isinstance(P[k], str) and P[k], k
E = P['engine']
assert E['oneDiscount'] is True and E['order'] == ['voucher', 'best_saving', 'ends_soonest', 'oldest'] and E['kinds'] == ['percent']
assert E['sources'] == ['voucher', 'promotion', 'invite'] and E['rounding'] == 'half_up_once_minor_units'
rider_lines = set(c['fareLines']['rider'])
assert set(E['discountableLines']) <= rider_lines
for fee in ('pickup_fee', 'app_fee', 'cancel_fee', 'reservation_fee', 'outstanding_fee', 'rider_raise', 'extras', 'airport'):
    assert fee not in E['discountableLines'], fee
assert P['paidBy'] == 'movera' and 'full fare' in P['driver'] and 'movera_credit' in P['driver']
H = P['texts']
assert H['betterOfferHint'] == {'en': 'Remove the code to use a better offer', 'sv': 'Ta bort koden för att få ett bättre erbjudande', 'fr': "Retirez le code pour profiter d'une meilleure offre"}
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
assert P['voucherStatus'] == ['applied', 'unknown', 'expired', 'paused', 'used_up', 'other_country', 'ride_type', 'min_fare', 'min_distance', 'nothing_to_discount']
assert P['vouchers']['codePattern'] == '^[A-Z0-9-]{4,24}$' and 'case' in P['vouchers']['unique']
for reason in P['reasons']:
    assert reason in c['errors']['reason'], reason
assert {'fraud_limits_required', 'everyone_needs_budget', 'voucher_code_taken', 'three_languages_required', 'design_media_id_only', 'promotions_setting_invalid'} <= set(P['reasons'])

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
    if not case.get('enabled', True): return None, False
    fits = [(amount(o, q), o) for o in case.get('promotions', [])]
    fits = sorted([(a, o) for a, o in fits if a], key=lambda t: (-t[0], t[1]['endsAt'], t[1]['createdAt'], t[1]['id']))
    best = fits[0] if fits else None
    v = case.get('voucher')
    va = amount(v, q) if v else None
    if va: return {'source': 'voucher', 'id': v['id'], 'amountMinor': va}, bool(best and best[0] > va)
    if best: return {'source': 'promotion', 'id': best[1]['id'], 'amountMinor': best[0]}, False
    return None, False
assert len(fx['quotes']) >= 7
for case in fx['quotes']:
    got, hint = pick(case)
    exp = case['expect']
    assert (got, hint) == (exp['appliedDiscount'], exp['betterOfferHint']), (case['name'], got, hint)
names = {x['name'] for x in fx['quotes']}
assert {'no_voucher_best_promotion', 'voucher_wins_smaller_with_hint', 'voucher_wins_bigger_no_hint', 'switch_off_country', 'tie_soonest_then_oldest', 'never_on_fees', 'voucher_ride_type_falls_back'} <= names
lk = fx['lockedTrip']
assert min(lk['lock']['capMinor'], pct(lk['changedBaseMinor'], lk['lock']['percentOff'])) == lk['expectCountedMinor']
assert fx['pausedPromotion']['paidMinor'] + fx['pausedPromotion']['heldMinor'] >= fx['pausedPromotion']['budgetMinor'] and fx['pausedPromotion']['status'] == 'paused'
sw = fx['perCountrySwitch']
assert sw == {'SE': False, 'FR': True}

spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']
ad = S['AppliedDiscount']
assert ad['required'] == ['source', 'id', 'amount', 'percentOff', 'paidBy'] and ad['properties']['paidBy']['enum'] == ['movera']
assert ad['properties']['source']['enum'] == ['voucher', 'promotion', 'invite']
q = S['Quote']['properties']
assert 'appliedDiscount' in q and q['betterOfferHint']['type'] == 'boolean' and q['voucherStatus']['enum'] == P['voucherStatus']
for f in ('appliedDiscount', 'betterOfferHint', 'voucherStatus'):
    assert f not in S['Quote'].get('required', []), f
vc = S['QuoteRequest']['properties']['voucherCode']
assert {x.get('type') for x in vc['oneOf']} == {'string', 'null'} and 'voucherCode' not in S['QuoteRequest'].get('required', [])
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
             ('/admin/promotions/cost', 'get'), ('/admin/vouchers', 'post'), ('/promotions/mine', 'get')):
    assert m in paths[p], (p, m)
assert paths['/promotions/mine']['get']['x-actor'] == ['rider']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and 'v0.18.213 (rider promotions' in md
print('verify_v0_18_213: promotions ok')
