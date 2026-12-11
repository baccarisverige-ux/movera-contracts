#!/usr/bin/env python3
# v0.18.209 (pay-in-car Movera credit ledger, Lane B job 1; rebuilt on v0.18.208 in promotions batch 0) and the owner
# decisions D4 (wallet first when discount + wallet exceed the fare), D6 (weekly Movera-credit cap per driver,
# CountryRules.moveraCredit.weeklyCapPerDriver, and the admin report of rider-driver pairs, GET /admin/finance/credit-pairs),
# D3/D7 noted for v0.18.214 (contract.json#moveraCredit, fixtures/movera_credit.json, openapi part 2230). Fails on main.
import json, yaml
from collections import defaultdict
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 209), 'version 0.18.209 or later'
M = c['moveraCredit']
assert M['since'] == '0.18.209' and M['switch']['default'] is False and c['configDefaults']['moveraCredit']['enabled'] is False, 'ships OFF'
assert 'movera_credit' in M['earningsKinds'] and 'movera_credit' in c['payouts']['lines']
assert 'mapCars' in c and c['configDocs']['keptKeys']['country_rules'][-1] == 'mapCars', 'map cars (v0.18.208) stays in'
# D4: wallet first, and later sources (v0.18.214) follow the same order.
assert 'WALLET is used FIRST' in M['order'] and 'v0.18.214' in M['order'] and 'min(stored credit, fare − wallet part)' in M['fixedAtStart']
# D6: weekly cap per driver, default and range per country.
W = M['weeklyCap']
cur = {'SE': 'SEK', 'FR': 'EUR', 'TN': 'TND'}
assert set(W['defaults']) == set(W['ranges']) == set(cur)
for k, v in W['defaults'].items():
    r = W['ranges'][k]
    assert v['currency'] == cur[k] and r['minMinor'] == 0 and r['minMinor'] <= v['amountMinor'] <= r['maxMinor'], k
assert c['configDefaults']['moveraCredit']['weeklyCapPerDriver'] == W['defaults']
# Owner-confirmed 2026-12-11: SE 1 000 kr, FR 100 EUR, TN 100 DT per driver per week, range 0-10x; over the cap the rider pays the difference.
assert {k: v['amountMinor'] for k, v in W['defaults'].items()} == {'SE': 100000, 'FR': 10000, 'TN': 100000}
assert all(W['ranges'][k]['maxMinor'] == 10 * W['defaults'][k]['amountMinor'] for k in cur)
assert 'Owner-confirmed 2026-12-11' in W['defaultsNote'] and 'to be confirmed' not in W['defaultsNote']
assert 'the rider pays the difference' in W['apply'] and 'The driver never pays it' in W['apply']
P = M['pairs']
assert (P['default'], P['min'], P['max']) == (5, 2, 50) and c['configDefaults']['moveraCredit']['pairTripsPerWeek'] == 5
assert 'no name, phone or position' in P['report'] and 'does not block' in P['report']
for r in ('invalid_credit_cap', 'invalid_period'):
    assert r in c['errors']['reason'], r
# D3/D7: vouchers after launch, fixed wallet credit only, noted for 214, not built.
assert 'v0.18.214' in M['later'] and 'fixed wallet credit only' in M['later'] and 'after launch' in M['later']
assert 'voucher' not in json.dumps(c['configDefaults']).lower(), 'no voucher setting built here'

spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']
CR = S['CountryRules']['properties']['moveraCredit']
assert CR['required'] == ['enabled'] and CR['additionalProperties'] is False
assert {x.get('$ref', x.get('type')) for x in CR['properties']['weeklyCapPerDriver']['oneOf']} == {'#/components/schemas/Money', 'null'}
pt = CR['properties']['pairTripsPerWeek']
assert (pt['minimum'], pt['maximum'], pt['default']) == (2, 50, 5)
assert S['FareLine']['properties']['paidBy']['enum'] == ['movera', 'rider']
assert 'WALLET is used FIRST' in S['CompletePreview']['properties']['moveraCredit']['description']
op = spec['paths']['/admin/finance/credit-pairs']['get']
assert op['x-permission'] == 'finance.read' and op['responses']['200']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/CreditPairPage'}
row = S['CreditPairRow']
assert row['additionalProperties'] is False and not {'name', 'phone', 'firstName', 'lat', 'lng', 'location'} & set(row['properties'])
assert '/admin/maps/cars-on-roads' in spec['paths'] and 'trail' in S['NearbyVehicle']['properties'], 'map cars stays in'

# Reference: the paid-end money (D4 order) and the weekly cap (D6), against the fixture.
def paid_end(total, wallet, credit, switch_on=True, method='cash'):
    if method != 'cash': return {'walletPart': 0, 'moveraCredit': 0, 'cashDue': 0}  # card / wallet trips: nothing in the car, never a credit
    if not switch_on: credit = 0
    wp = min(wallet, total)
    mc = min(credit, total - wp)
    return {'walletPart': wp, 'moveraCredit': mc, 'cashDue': total - wp - mc}
def fixed_credit(cap, used, discount):
    return discount if cap is None else max(0, min(discount, cap - used))
fx = json.load(open('fixtures/movera_credit.json'))
for t in fx['trips']:
    disc = -sum(l['amount']['amountMinor'] for l in t['fareLines'] if l['code'] == 'discount' and l.get('paidBy') == 'movera')
    got = paid_end(t['total'], t['wallet'], disc, t['switchOn'], t['paymentMethod'])
    assert (got['cashDue'], got['moveraCredit']) == (t['expect']['cashDue'], t['expect']['moveraCredit']), t['name']
    assert t['paymentMethod'] != 'cash' or got['cashDue'] + got['moveraCredit'] + got['walletPart'] == t['total'], t['name']
for t in fx['walletFirst']:
    assert paid_end(t['total'], t['wallet'], t['credit']) == t['expect'], t['name']
assert any(t['wallet'] + t['credit'] > t['total'] for t in fx['walletFirst'])
for t in fx['weeklyCap']:
    mc = fixed_credit(t['cap'], t['weekUsed'], t['discount'])
    assert mc == t['expect']['moveraCredit'] == t['expect']['discountPaidByMovera'], t['name']
pr = fx['pairs']
agg = defaultdict(lambda: {'trips': 0, 'creditTrips': 0, 'weeksOver': 0})
for t in pr['trips']:
    a = agg[(t['riderId'], t['driverId'])]
    a['trips'] += t['count']; a['creditTrips'] += t['credits']; a['weeksOver'] += t['count'] >= pr['threshold']
got = sorted(({'riderId': r, 'driverId': d, **a} for (r, d), a in agg.items() if a['weeksOver']), key=lambda x: -x['trips'])
assert got == pr['expect'], got
# Tax labels (promotions batch 1): Movera's part is a promotion paid on behalf of the rider, part of the fare; never a bonus.
T = M['texts']
for k in ('line', 'ledgerLine', 'receiptFare', 'receiptPaidToDriver', 'driverCollect', 'promotionCost'):
    assert set(T[k]) == {'sv', 'en', 'fr'}, k
assert T['ledgerLine']['en'] == 'Promotion paid by Movera on behalf of the rider, part of the fare for trip {trip}'
assert all('{trip}' in v for v in T['ledgerLine'].values()) and all('{cash}' in v and '{credit}' in v for v in T['driverCollect'].values())
assert 'bonus' not in json.dumps(T).lower() and 'FULL fare' in M['labels'] and "driver's name" in M['labels']
# Owner 2026-12-11 (settlement): the credit is netted against the commission in the cash settlement only; never extra income.
assert 'ends with the full fare less the commission' in M['settlement'] and 'NOT added to net' in M['earnings'] and 'does NOT add' in M['dac7']
assert 'are NOT added' in c['driverIncomeYear']['money']['netEarnings']
# Owner 2026-12-11 (commissionCap): the credit of a ride is never above Movera's commission on it; Movera's net commission >= 0.
assert 'never pays from its pocket' in M['commissionCap'] and 'min(60, 40) = 40' in M['settlement']
_fx = json.load(open('fixtures/movera_credit.json'))['commissionCap']
assert len(_fx) >= 3
for t in _fx:
    mc = max(0, min(t['discount'], t['commission']))
    cash = t['total'] - mc
    got = {'moveraCredit': mc, 'cashDue': cash, 'settlement': mc - t['commission'], 'driverEndsWith': cash + mc - t['commission'], 'moveraNetCommission': t['commission'] - mc}
    assert got == t['expect'] and got['moveraNetCommission'] >= 0 and got['driverEndsWith'] == t['total'] - t['commission'], t['name']
# Owner 2026-12-11 (taximeter, Fable build order A): the full fare as a fixed price, the split rider + "faktura/kredit Movera".
TX = M['taximeter']
assert 'FULL fare goes in the taximeter as a fixed price' in TX['owner'] and 'Never use the taximeter' in TX['owner']
assert c['configDefaults']['moveraCredit']['taximeterLine'] == {'enabled': False}, 'taximeter line ships OFF'
assert 'taximeter_needs_credit' in TX['setting']['needsCredit'] and 'taximeter_needs_credit' in c['errors']['reason']
assert 'driver view only' in TX['field'] and 'byte-identical' in TX['setting']['off']
assert TX['invariant'].startswith('collectFromRider + moveraPart + walletPart = fixedPrice')
TT = TX['texts']
assert TT['taximeterFixed']['sv'] == 'Taxameter: {fare} (fast pris)' and TT['collectFromRider']['sv'] == 'Ta betalt av resenären: {cash}'
assert TT['moveraPart']['sv'] == 'Faktura/kredit Movera: {credit}' and TT['neverDiscountButton']['sv'] == 'Använd aldrig taxameterns rabattknapp.'
assert TT['rekey']['sv'] == 'Priset har ändrats. Nytt fast pris i taxametern: {fare}.' and TT['lockedAtStart']['sv'] == 'Beloppet låses när resan startar.'
for k, v in TT.items():
    assert set(v) == {'sv', 'en', 'fr'}, k
    for ph in ('{fare}', '{cash}', '{credit}'):
        assert len({ph in x for x in v.values()}) == 1, (k, ph)
tm = S['Taximeter']
assert tm['required'] == ['fixedPrice', 'collectFromRider', 'moveraPart', 'final'] and tm['additionalProperties'] is False
assert S['TripProjection']['properties']['taximeter']['allOf'] == [{'$ref': '#/components/schemas/Taximeter'}]
assert S['CompletePreview']['properties']['taximeter']['allOf'] == [{'$ref': '#/components/schemas/Taximeter'}]
tl = CR['properties']['taximeterLine']
assert tl['required'] == ['enabled'] and tl['additionalProperties'] is False and tl['properties']['enabled']['default'] is False
def taximeter(t):
    # Shown only when the setting was on at accept AND the fare had a Movera discount then; once shown it stays (moveraPart 0 allowed).
    if not t['settingOn'] or t.get('discountAtAccept', t['discount']) <= 0: return None
    if t['boarded']:
        mp = max(0, min(t['storedCredit'] or 0, t['total'] - t['wallet']))
    else:
        mp = max(0, min(t['discount'], t['commission'], t['total'] - t['wallet']))
    fee = t.get('earlierFee', 0)
    cash = t['total'] - t['wallet'] - mp
    fee_cash = min(fee, cash)
    out = {'fixedPrice': t['total'] - fee, 'collectFromRider': cash - fee_cash, 'moveraPart': mp, 'final': t['boarded']}
    return {**out, 'earlierFee': fee_cash} if fee_cash > 0 else out
_tx = fx['taximeter']
assert {'before_boarding_expected', 'after_boarding_final', 'wallet_first', 'weekly_cap_lowered', 'route_change_new_fare', 'setting_off_absent', 'weekly_cap_left_zero_stays_full_collect', 'discount_removed_at_boarding_stays_full_collect'} <= {t['name'] for t in _tx}
assert 'earlierFee' in S['Taximeter']['properties'] and '{fee}' in TT['earlierFee']['sv'] and 'NOT part of the taximeter' in TX['earlierFee'] and 'waiting charged at boarding' in TX['routeChange']
assert TT['rekeyDone']['sv'] == 'Nytt pris inslaget' and 'texts.rekeyDone' in TX['routeChange']
assert 'Once shown it stays to the end' in TX['field'] and TT['noMoveraPart']['sv'] == 'Ingen Movera-del på den här resan.' and 'keyedPrice' in S['Taximeter']['properties'] and 'keyedPrice' in TX['routeChange']
for t in _tx:
    got = taximeter(t)
    assert got == t['expect'], (t['name'], got)
    assert got is None or (got['collectFromRider'] + got.get('earlierFee', 0) + got['moveraPart'] + min(t['wallet'], t['total']) == got['fixedPrice'] + t.get('earlierFee', 0) and got['collectFromRider'] >= 0), t['name']
# Owner 2026-12-11 (receipt number): per country and year, at every paid end, never reused, gap-free.
import re
RN = M['receiptNumber']
assert 'gap-free' in RN['owner'] and 'every trip' in RN['owner'] and 'no gap' in RN['gapFree']
pat = re.compile(RN['pattern'])
assert all(pat.fullmatch(x) for x in fx['receiptNumber']['valid']) and not any(pat.fullmatch(x) for x in fx['receiptNumber']['invalid'])
for k in ('Receipt', 'TripFinish', 'PayoutMoveraPart'):
    assert S[k]['properties']['receiptNumber']['pattern'] == RN['pattern'] and 'receiptNumber' not in S[k].get('required', []), k
for sq in fx['receiptNumber']['sequence']:
    n, got = 0, {}
    for t in sq['paidEnds']:
        if t in sq['rolledBack']: continue
        n += 1; got[t] = f"{sq['country']}-{sq['year']}-{n:06d}"
    assert got == sq['expect'], sq
# Payout.moveraParts: one row per movera_credit entry, signed, sums to the movera_credit line; driver and admin views.
pp = fx['payoutParts']
line = next(l['amountMinor'] for l in pp['lines'] if l['code'] == 'movera_credit')
assert sum(r['amount']['amountMinor'] for r in pp['moveraParts']) == line and any(r['amount']['amountMinor'] < 0 for r in pp['moveraParts'])
assert [r['endedAt'] for r in pp['moveraParts']] == sorted(r['endedAt'] for r in pp['moveraParts'])
assert S['Payout']['properties']['moveraParts']['items'] == {'$ref': '#/components/schemas/PayoutMoveraPart'}
assert S['PayoutMoveraPart']['required'] == ['tripId', 'endedAt', 'amount'] and S['PayoutMoveraPart']['additionalProperties'] is False
assert 'GET /driver/payouts' in M['payoutParts']['rule'] and 'formula guard' in M['payoutParts']['csv']
print('verify_v0_18_209: taximeter line, receipt number, payout Movera parts ok')
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.209 (pay-in-car Movera credit ledger' in md + open('CHANGELOG.md', encoding='utf-8').read()
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('verify_v0_18_209: movera credit, D4 wallet first, D6 weekly cap + pairs ok')
# 2026-12-11: the map cars fixture (v0.18.208) uses obviously fake car keys, so secret scanners (gitleaks generic-api-key)
# do not flag the synced contract copy in the apps.
import re as _re
_keys = [x['key'] for a in json.load(open('fixtures/map_cars.json'))['answers']['valid'] + [r['answer'] for r in json.load(open('fixtures/map_cars.json'))['answers']['rejected']] for x in a['items']]
assert _keys and all(_re.fullmatch(r'car_demo_\d{3}', k) for k in _keys), _keys
print('verify_v0_18_209: map cars fixture keys are fake ok')

