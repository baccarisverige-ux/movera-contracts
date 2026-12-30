#!/usr/bin/env python3
# v0.18.213 DRAFT (rider promotions + wallet vouchers; Lane B job 2, Rules plan/PROMOTIONS-STEPS-S2.md a2): one automatic
# discount per ride (promotion or invite credit, never stacked), Movera pays (driver earns the full fare, credited the
# discount), fraud limits required, holds, price lock, enrolment, look defaults black / #347F54 (v0.18.231; was #2563EB), CountryRules.promotions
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
assert (L['bandColour'], L['tagColour'], L['textContrastMin']) == ('#000000', '#347F54', 4.5)  # v0.18.231: green (was #2563EB)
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
    if 'commissionMinor' in q: a = min(a, q['commissionMinor'])  # owner 2026-12-11: never above Movera's commission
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
assert pc['properties']['bandColour']['default'] == '#000000' and pc['properties']['tagColour']['default'] == '#347F54'
d = S['PromotionDesignInput']
assert d['required'] == ['mediaId'] and d['additionalProperties'] is False and 'url' not in d['properties']
paths = spec['paths']
for p, m in (('/admin/promotions', 'post'), ('/admin/promotions/{promotionId}/start', 'post'), ('/admin/promotions/{promotionId}/pause', 'post'),
             ('/admin/promotions/{promotionId}/end', 'post'), ('/admin/promotions/{promotionId}/budget', 'put'), ('/admin/promotions/{promotionId}/results', 'get'),
             ('/admin/promotions/cost', 'get'), ('/admin/vouchers', 'post'), ('/admin/vouchers', 'get'), ('/promotions/mine', 'get'), ('/rider/vouchers/redeem', 'post')):
    assert m in paths[p], (p, m)
assert paths['/promotions/mine']['get']['x-actor'] == ['rider'] and paths['/rider/vouchers/redeem']['post']['x-actor'] == ['rider']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and 'v0.18.213 (rider promotions' in md + open('CHANGELOG.md', encoding='utf-8').read() and 'betterOfferHint' not in md.split('\nv0.18.205')[0]  # v0.18.221: the v0.18.213 note moved to CHANGELOG.md
assert [p['name'] for p in paths['/admin/vouchers']['get']['parameters'][:4]] == ['country', 'status', 'cursor', 'limit'] and S['VoucherPage']['required'] == ['items', 'nextCursor']
print('verify_v0_18_213: promotions ok')
# Owner D4 / D6 (restack on v0.18.209): promotions use the wallet-first order and the weekly cap.
assert 'WALLET is used FIRST' in c['promotions']['walletFirst'] and 'weeklyCapPerDriver' in c['promotions']['walletFirst'] and 'WALLET is used FIRST' in c['moveraCredit']['order']
print('verify_v0_18_213: wallet first + weekly cap ok')
# Wiring (server PR #388, 2026-12-11): list / read / edit, card library + public picture, GET /rider/promotions/active,
# Promotion / PromotionResults as served, switch and booking refusals, vouchers kept OFF (owner D3 / D7).
import re as _re
_c = json.load(open('contract.json'))
_W = _c['promotions']['wiring']
_sp = yaml.safe_load(open('openapi.yaml'))
_S, _P = _sp['components']['schemas'], _sp['paths']
for _k in ('setting', 'quote', 'fareLine', 'booking', 'counting', 'edit', 'actions', 'list', 'cards', 'cardFile', 'active', 'results', 'open', 'vouchersLaunch'):
    assert isinstance(_W[_k], str) and _W[_k], _k
assert 'promotions_need_movera_credit' in _W['setting'] and 'promotions_off' in _W['setting'] and 'voucher_invalid' in _W['setting']
assert 'AFTER launch' in _W['vouchersLaunch'] and 'fixed wallet credit only' in _W['vouchersLaunch'] and 'v0.18.213 only' in _W['vouchersLaunch']
assert 'wallet first' in _W['counting'] and 'BEFORE the Movera credit is fixed' in _W['counting']
for _r in ('promotions_need_movera_credit', 'discount_not_available', 'promotion_locked_field', 'card_required', 'promotions_off', 'card_image_bad_type',
           'card_image_wrong_size', 'card_image_too_big', 'card_alt_required', 'card_name_required', 'card_not_found'):
    assert _r in _c['promotions']['reasons'] and _r in _c['errors']['reason'], _r
_AP = _c['adminPermissions']
for _perm in ('riders.promotions.start', 'riders.promotions.look'):
    assert _perm in _AP['values'] and _perm in _AP['groups']['act'], _perm
_ROUTES = {
    ('get', '/admin/promotions'): 'riders.read', ('get', '/admin/promotions/{promotionId}'): 'riders.read',
    ('post', '/admin/promotions'): 'riders.promotions', ('put', '/admin/promotions/{promotionId}'): 'riders.promotions',
    ('post', '/admin/promotions/{promotionId}/start'): None, ('post', '/admin/promotions/{promotionId}/pause'): None,
    ('post', '/admin/promotions/{promotionId}/end'): None, ('put', '/admin/promotions/{promotionId}/budget'): None,
    ('get', '/admin/promotions/{promotionId}/results'): 'riders.read', ('get', '/admin/promotions/cost'): 'finance.read',
    ('get', '/admin/vouchers'): 'riders.read', ('post', '/admin/vouchers'): 'finance.edit',  # v0.18.343 round 2 (promotions.vouchers.moneyRules.permission; was riders.promotions)
   
    ('get', '/admin/promotions/cards'): 'riders.read', ('post', '/admin/promotions/cards'): 'riders.promotions',
    ('put', '/admin/promotions/cards/{cardId}'): 'riders.promotions',
}
for (_m, _p), _perm in _ROUTES.items():
    _o = _P[_p][_m]
    assert _o['x-actor'] == ['admin'] and _o.get('x-permission') == _perm, (_m, _p, _o.get('x-permission'))
assert 'promotion_role' in _P['/admin/promotions/{promotionId}/start']['post']['description']
assert 'multipart/form-data' in _P['/admin/promotions/cards']['post']['requestBody']['content']
_cf = _P['/promotions/cards/{cardId}/{file}']['get']
assert _cf['security'] == [] and _cf.get('x-public') is True and '401' not in _cf['responses']
assert _cf['responses']['200']['headers']['Cache-Control']['schema']['enum'] == ['public, max-age=31536000, immutable']
assert _P['/rider/promotions/active']['get']['x-actor'] == ['rider'] and _P['/promotions/mine']['get']['x-actor'] == ['rider']
assert 'discount_not_available' in _P['/trips']['post']['description']
assert sum(1 for _p in _P if _p.endswith('/vouchers/redeem')) == 1 and _P['/rider/vouchers/redeem']['post']['x-actor'] == ['rider']
assert _P['/admin/promotions']['post']['requestBody']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/PromotionInput'}
assert 'cardId' in _S['PromotionCreate']['properties'] and 'capMinor' not in _S['Promotion']['properties'] and _S['Promotion']['properties']['cap'] == {'$ref': '#/components/schemas/Money'}
def _ok(v, sc):
    if '$ref' in sc: return _ok(v, _S[sc['$ref'].split('/')[-1]])
    if 'allOf' in sc and not all(_ok(v, x) for x in sc['allOf']): return False
    if 'oneOf' in sc: return sum(_ok(v, x) for x in sc['oneOf']) == 1
    t = sc.get('type')
    if t == 'integer' and (isinstance(v, bool) or not isinstance(v, int)): return False
    if t == 'number' and (isinstance(v, bool) or not isinstance(v, (int, float))): return False
    if t in {'object': 1, 'array': 1, 'string': 1, 'boolean': 1, 'null': 1} and not isinstance(v, {'object': dict, 'array': list, 'string': str, 'boolean': bool, 'null': type(None)}[t]): return False
    if 'enum' in sc and v not in sc['enum']: return False
    if 'minimum' in sc and v < sc['minimum']: return False
    if 'maximum' in sc and v > sc['maximum']: return False
    if t == 'string' and ('minLength' in sc and len(v) < sc['minLength'] or 'maxLength' in sc and len(v) > sc['maxLength']): return False
    if t == 'string' and 'pattern' in sc and not _re.search(sc['pattern'], v): return False
    if t == 'array':
        return ('maxItems' not in sc or len(v) <= sc['maxItems']) and all(_ok(x, sc['items']) for x in v)
    if t == 'object':
        pr = sc.get('properties', {})
        if any(k not in v for k in sc.get('required', [])): return False
        if sc.get('additionalProperties') is False and any(k not in pr for k in v): return False
        return all(_ok(x, pr[k]) for k, x in v.items() if k in pr)
    return True
_fx = json.load(open('fixtures/promotions.json'))['wiring']
_n = 0
for _name, _case in _fx.items():
    if _name == 'note': continue
    _sch = {'$ref': '#/components/schemas/' + _case['schema']}
    for _v in _case['valid']:
        assert _ok(_v, _sch), (_name, 'valid rejected'); _n += 1
    for _r in _case['rejected']:
        assert not _ok(_r['value'], _sch), (_name, 'should be rejected: ' + _r['why']); _n += 1
_fl = _fx['tripFareLines']
assert sum(l['amount']['amountMinor'] for l in _fl['valid'] if l.get('paidBy') != 'movera') == _fl['total']['amountMinor'], 'the discount line is a memo line outside the total'
assert _fx['activePromotion']['valid'][1] == {'promotion': None}
print('verify_v0_18_213: wiring ok (%d fixture values)' % _n)
# Owner money rule 2026-12-11: discount = min(percent x ride part, capMinor (required, > 0), Movera's commission).
_E = _c['promotions']['engine']
assert 'never pays from its own pocket' in _E['neverOwnPocket'] and 'A ride with no commission gets no discount' in _E['neverOwnPocket']
assert 'capMinor' in _S['PromotionCreate']['required'] and _S['PromotionCreate']['properties']['capMinor']['minimum'] == 1
assert 'never pays from its own pocket' in _S['AppliedDiscount']['description'] and "Movera's commission" in _S['PromotionCreate']['properties']['capMinor']['description']
_cr = {q['name']: q for q in json.load(open('fixtures/promotions.json'))['quotes'] if q['name'].startswith('commission_rule_')}
assert len(_cr) == 4 and _cr['commission_rule_small_fare_capped_at_commission']['expect']['appliedDiscount']['amountMinor'] == _cr['commission_rule_small_fare_capped_at_commission']['quote']['commissionMinor']
assert _cr['commission_rule_no_commission_no_discount']['expect']['appliedDiscount'] is None
print('verify_v0_18_213: commission rule ok')
# Owner 2026-12-11 FINAL form of promotions.onePerRider: nothing refused for shared riders, one open slot per rider,
# handover to the oldest running promotion whose audience has him when his promotion ends, held-riders warning.
_O = _c['promotions']['onePerRider']
assert 'never in two promotions' in _O['rule'] and 'promotion_rider_slots' in _O['rule'] and 'NOTHING IS REFUSED' in _O['noRefusal'] and _O['datesNotLooked'] is True
assert (_O['handoverInTransaction'], _O['sweepMinutes'], _O['sweepJob'], _O['maxRidersListed']) == (500, 5, 'sweep_promotions', 20)
assert 'nothing is refused there either' in _O['groupSide'] and 'ridersHeldByAnotherPromotion' in _O['groupSide']
assert 'promotion_overlap' not in _c['promotions']['reasons'] and 'promotion_overlap' not in _c['errors']['reason']
assert 'promotion_overlap' not in json.dumps(_sp), 'no promotion_overlap anywhere in openapi'
for _p, _m in (('/admin/promotions', 'post'), ('/admin/promotions/{promotionId}', 'put'), ('/admin/promotions/{promotionId}/start', 'post')):
    assert 'NOTHING IS REFUSED' in _P[_p][_m]['description'], (_p, _m)
_hr = _P['/admin/promotions/{promotionId}/held-riders']['get']
assert _hr['x-actor'] == ['admin'] and _hr['x-permission'] == 'riders.read' and _hr['responses']['200']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/HeldRiders'}
_ov = json.load(open('fixtures/promotions.json'))['onePerRider']
for _v in _ov['heldRiders']['valid']:
    assert _ok(_v, {'$ref': '#/components/schemas/HeldRiders'}), _v
for _r in _ov['heldRiders']['rejected']:
    assert not _ok(_r['value'], {'$ref': '#/components/schemas/HeldRiders'}), _r['why']
def _wants(p, rider):
    return p['status'] == 'running' and (p['audience'] == 'everyone' or rider in p.get('riders', []))
def _replay(case):
    ps = {p['id']: dict(p) for p in case['promotions']}
    slot = dict(case['slots'])
    st = case['step']
    waiting = {}
    if st['kind'] == 'start':
        ps[st['promotion']]['status'] = 'running'
        for r in ps[st['promotion']].get('riders', []):
            if slot.get(r) is None: slot[r] = st['promotion']  # enrolled only when no other promotion holds him
    else:
        if st['kind'] == 'end':
            ps[st['promotion']]['status'] = 'ended'
            movers = [r for r, h in slot.items() if h == st['promotion']]
        else:  # paid_end that uses the rider's last ride: only he moves, the promotion keeps running
            assert st['kind'] == 'paid_end' and slot.get(st['rider']) == st['promotion']
            movers = [st['rider']]
        for r in movers:
            slot[r] = None
            for p in sorted(ps.values(), key=lambda p: (p['createdAt'], p['id'])):
                if p['id'] == st['promotion'] or not _wants(p, r):
                    continue  # never back to the promotion he leaves (ended, or no rides left in it)
                if p.get('maxRiders') is not None and sum(1 for h in slot.values() if h == p['id']) >= p['maxRiders']:
                    waiting[r] = p['id']  # waits on ITS list, does not try the next one
                else:
                    slot[r] = p['id']
                break
    case['_status'] = {k: v['status'] for k, v in ps.items()}
    return slot, waiting
for _case in _ov['cases']:
    _slot, _wait = _replay(_case)
    for _r, _h in _case['expect']['slot'].items():
        assert _slot.get(_r) == _h, (_case['name'], _r, _slot.get(_r))
    assert _wait == _case['expect'].get('waitingOn', {}), (_case['name'], _wait)
    for _r, _h in _case['expect'].get('quoteDiscountFrom', {}).items():
        assert _slot[_r] == _h, _case['name']
    assert len(set(_slot.keys())) == len(_slot), 'never two open slots'
    for _pid, _s in _case['expect'].get('promotionStatus', {}).items():
        assert _case['_status'][_pid] == _s, (_case['name'], _pid)
assert {c['name'] for c in _ov['cases']} >= {'hold_second_started_but_not_applied', 'handover_on_admin_end', 'handover_skips_paused', 'handover_not_in_audience'}
assert 'keeps the discount' in _c['promotions']['counting'] and 'never shows the full fare in between' in _c['promotions']['counting']
print('verify_v0_18_213: one promotion per rider, final form (no refusal, handover, held-riders) ok')
# Builder notes 2026-12-11 (owner decision): slot closes when ALL rides are used; oldest then promotionId; waiting blocks the next; heldBy = OLDER promotions only.
assert 'used ALL his rides per rider' in _O['rule'] and 'paid ends; held ones do not count' in _O['rule']
assert 'OR when the rider has used ALL his rides' in _O['handover'] and 'created first, then promotionId' in _O['handover'] and 'does NOT try the next promotion' in _O['handover']
assert 'OLDER not-ended promotions' in _O['heldRiders'] and 'never has an entry with riders 0' in _O['heldRiders']
assert 'waiting list' in _c['promotions']['enrolment']
assert {'handover_rides_used', 'waiting_blocks_the_next'} <= {c['name'] for c in _ov['cases']}
for _v in _ov['heldRiders']['valid']:
    assert all(h['riders'] == 'all' or h['riders'] >= 1 for h in _v['heldBy'])
print('verify_v0_18_213: rides-used handover, waiting list, older heldBy ok')
# Supervisor decision 2026-12-11: the admin warning wording (admin #445).
_WT = _O['warningText']
_tail = "They'll join this one when A ends or their rides on A are used."
assert all(_WT[k].endswith(_tail) for k in ('many', 'one', 'all')) and _WT['one'].startswith('1 rider is') and _WT['all'].startswith('All riders shared')
assert _tail in _O['heldRiders'] and _tail in _P['/admin/promotions/{promotionId}/held-riders']['get']['description']
print('verify_v0_18_213: warning wording ok')
# Rebuilt on rider groups 0.18.210 (#249): heldByPromotions on the single-group read; ruleKeys.promotions_used source; inUse writes.
_RG = _c['riderGroups']
_G = _S['RiderGroupDetail']
assert 'heldByPromotions' in _G['required'] and 'heldByPromotions' not in _S['RiderGroup']['properties']
assert _G['properties']['heldByPromotions']['items']['required'] == ['promotionId', 'name', 'riders'] and _G['properties']['heldByPromotions']['items']['properties']['riders']['minimum'] == 1
assert 'riderIds' not in _G['properties']['heldByPromotions']['items']['properties'], 'counts only, never rider ids'
assert _P['/admin/rider-groups/{groupId}']['get']['responses']['200']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/RiderGroupDetail'}
assert _P['/admin/rider-groups']['get']['responses']['200']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/RiderGroupList'}
assert 'promotion_holds in state counted' in _RG['ruleKeys']['promotions_used']['source'] and 'rider_group_uses (active true)' in _RG['inUse']
_GN = _c['promotions']['onePerRider']['groupHeldByPromotions']
assert "They'll join when {name} ends." not in _GN['note'] and _GN['wording'] == {'many': 'warningText.many', 'one': 'warningText.one'}
for _k in ('many', 'one'):  # the group line = the promotion warning with A = {name}
    assert _O['warningText'][_k].replace('X riders', '{riders} riders').replace('promotion A', 'promotion {name}').replace('when A ends', 'when {name} ends').replace('rides on A', 'rides on {name}') in _GN['note'], _k
print('verify_v0_18_213: rider groups hook (heldByPromotions, promotions_used, inUse) ok')
