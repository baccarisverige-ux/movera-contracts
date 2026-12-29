#!/usr/bin/env python3
"""v0.18.343 (money check of 2026-12-29): the repairs' texts and fields. Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 343), c['version']
cp = c['completePreview']
assert 'price_changed' in cp['cashCount'] and 'with or without previewId' in cp['cashCount'] and 'never booked' in cp['cashCount']
assert 'may not be below the cash part owed' in cp['unfrozen'] and 'keeps its old rule' in cp['unfrozenBefore0_18_343']
assert 'payout_below_zero' in c['priceDisplay']['payoutSummary']['markPaidBelowZero'] and 'Driver paid Movera' in c['priceDisplay']['payoutSummary']['markPaidBelowZero']
assert 'vouchers_not_ready' in c['promotions']['vouchers']['createStopped'] and 'REPLACED' in c['promotions']['vouchers']['createStopped']
# Round 2 (owner 2026-12-29): voucher money rules, netting, Stripe-form zones, first bank baseline, money alerts.
mr = c['promotions']['vouchers']['moneyRules']
assert mr['approvalAction'] == 'money.voucher_create' and 'finance.edit' in mr['permission'] and 'zone_out_of_scope' in mr['scope']
assert mr['maxPerRider']['SEK'] == {'amountMinor': 50000, 'currency': 'SEK'} and mr['secondAdminAbove']['SEK'] == {'amountMinor': 20000, 'currency': 'SEK'}
assert 'voucher_too_large' in mr['maxPerRiderNote'] and 'own_request' in mr['secondAdminNote'] and 'admin_update_required' in mr['secondAdminNote']
nt = c['debtModel']['driverOwesNetting']
assert 'open payouts above 0' in nt['owed'] and 'same transaction' in nt['markPaid'] and 'settledAgainstDebt' in nt['view']
sz = c['driverBankDetails']['approvedBank']['stripeZone']
assert 'active' in sz['rule'] and 'keeps its review' in sz['rule'] and 'bankChange' in sz['rule']
assert 'baseline' in c['payoutHold']['bankChange']['firstBankAppRead']
ad = c['alertDesk']
for k in ('cash_short', 'fee_waived', 'payout_missed'):
    assert ad['kindGroups'][k] == 'money' and ad['serverDetection']['kindDefaults'][k]['level'] == 'important', k
rc = c['onTrip']['routeChange']
assert 'ends the change as expired' in rc['acceptAfterFareMoved'] and 'kept on the new price' in rc['acceptAfterFareMoved']
assert 'starts again at 0' in rc['rebookedPrice']
assert 'lost bank disputes' in c['cardPayments']['refundRealMoneyCap'] and 'only refunds that went to the wallet' in c['cardPayments']['refundRealMoneyCap']
assert 'end of the last payout made' in c['payouts']['schedule']['rhythmChange']
assert 'fee_max_required' in c['debtModel']['feeRoom'] and 'written waived' in c['debtModel']['feeRoom']
assert 'radiusMeters 50 to 5000' in c['pricing']['fixedRoutePlaces'] and 'is ignored for the price' in c['pricing']['fixedRoutePlaces']
assert 'never shown as 0' in c['kpis']['money']['cardLosses'] and 'cardLosses' not in c['kpis']['fields']
assert 'comes back to the rider once' in c['finish']['refund']['carriedFee']
assert 'minimum_adjust' in c['sellerDetails']['invoice']['adjustmentLine'] and 'adjustment' not in c['sellerDetails']['invoice']['lineTypes']
assert 'change_too_late' in c['bookLater']['rider']['changeInsideFee']
y = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S, P = y['components']['schemas'], y['paths']
for k in ('fromPlace', 'toPlace'):
    f = S['FixedRoute']['properties'][k]
    assert f['required'] == ['lat', 'lng', 'radiusMeters'] and f['additionalProperties'] is False and f['properties']['radiusMeters'] == {'type': 'integer', 'minimum': 50, 'maximum': 5000}, k
    assert k not in S['FixedRoute']['required'], k
assert S['KpiDay']['properties']['cardLosses']['type'] == 'integer' and 'cardLosses' not in S['KpiDay']['required']
for p, t in (('/trips/{tripId}/complete', 'price_changed'), ('/admin/payouts/{payoutId}/paid', 'payout_below_zero'), ('/admin/vouchers', 'vouchers_not_ready'),
             ('/trips/{tripId}/reschedule', 'cancel-fee minutes'), ('/trips/{tripId}/route-change/accept', 'expired')):
    assert t in P[p]['post']['description'], p
assert S['Payout']['properties']['settledAgainstDebt']['allOf'] == [{'$ref': '#/components/schemas/Money'}] and 'settledAgainstDebt' not in S['Payout'].get('required', [])
assert P['/admin/vouchers']['post']['x-permission'] == 'finance.edit' and '202' in P['/admin/vouchers']['post']['responses']
for v in ('pause', 'resume', 'end'):
    assert P['/admin/vouchers/{voucherId}/' + v]['post']['x-permission'] == 'finance.edit', v
head = open('CONTRACT.md', encoding='utf-8').read().split('\n')
assert head[0] == f"# Movera shared contract v{c['version']}" or tuple(int(x) for x in c['version'].split('.')) > (0, 18, 343)
print('v0.18.343 ok')
