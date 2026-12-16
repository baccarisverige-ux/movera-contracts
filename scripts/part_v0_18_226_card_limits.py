#!/usr/bin/env python3
# v0.18.226 part (payment builder P1, step 1: Fable security H2 / fix plan 4, owner Q1 2026-12-16): card-testing limits,
# wallet binding, SavedCard.brand "link". Run by scripts/verify_v0_18_226.py (from the repository root). Fails before
# v0.18.226 or when a key it checks is missing (never passes silently).
import json, os, yaml
assert os.path.isfile('contract.json') and os.path.isfile('openapi.yaml'), 'run from the contracts repository root'
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 226), 'version 0.18.226 or later'
spec = yaml.safe_load(open('openapi.yaml'))
S, Pa = spec['components']['schemas'], spec['paths']
assert spec['info']['version'] == c['version'], 'openapi version'
CP = c['cardPayments']

# Step 1 (fix plan 4, Fable security H2; owner Q1 2026-12-16): card-testing limits per rider, in the database.
L = CP['cardTestingLimits']
assert L['since'] == '0.18.226'
assert (L['defaults']['perHour'], L['defaults']['perDay'], L['defaults']['blockHours']) == (3, 10, 24), 'owner Q1 numbers'
for k in ('perHour', 'perDay', 'blockHours'):
    lo, hi = L['bounds'][k]
    assert 1 <= lo <= L['defaults'][k] <= hi, k
for k in ('note', 'counts', 'notCounted', 'blocked', 'notBlocked', 'cashStillWorks', 'success', 'adminSetting', 'adminRider', 'storage', 'oldLimit', 'inFlight'):
    assert isinstance(L[k], str) and L[k], k
for w in ('setup_intent.setup_failed', 'POST /trips', 'route change', 'payment_method_not_available', 'once per Stripe event id'):
    assert w in L['counts'], w
for w in ('3-D Secure', 'payments_unavailable'):
    assert w in L['notCounted'], w
for p in ('POST /rider/cards/setup-intent', 'POST /rider/cards', 'POST /trips', 'PATCH /trips/{tripId} (payment switch)'):
    assert p in L['blocked'], p
assert 'card_setup_rate_limited' in L['oldLimit'] and 'kept' in L['oldLimit']
assert 'card_attempts_blocked' in CP['errors'] and '429' in CP['errors']['card_attempts_blocked']
for lang in ('en', 'sv', 'fr'):
    assert CP['errorTexts']['card_attempts_blocked'][lang], lang
W = CP['walletBinding']
assert W['since'] == '0.18.226'
for w in ('card.wallet.type', 'payment_method_not_available', 'rider_cards', 'pi_'):
    assert w in W['rule'], w
assert 'payment_method_not_available' in CP['errors'] and 'walletBinding' in CP['errors']['payment_method_not_available']
for lang in ('en', 'sv', 'fr'):
    assert CP['errorTexts']['payment_method_not_available'][lang], lang

for sch in ('AdminCardTestingLimits', 'AdminCardTestingLimitsCommand', 'AdminRiderCardBlock', 'AdminRiderCardBlockClear'):
    assert sch in S, sch
assert set(S['AdminCardTestingLimits']['required']) >= {'perHour', 'perDay', 'blockHours', 'updatedAt'}
assert set(S['AdminRiderCardBlock']['required']) >= {'blocked', 'failuresLastHour', 'failuresLastDay'}
assert S['AdminRiderCardBlockClear']['required'] == ['reason']
g, p = Pa['/admin/payments/card-limits']['get'], Pa['/admin/payments/card-limits']['put']
assert g['x-permission'] == 'finance.read' and p['x-permission'] == 'settings.publish'
rb = Pa['/admin/riders/{riderId}/card-block']['get']
rc = Pa['/admin/riders/{riderId}/card-block/clear']['post']
assert rb['x-permission'] == 'finance.read' and rc['x-permission'] == 'finance.edit'
for path, method in (('/rider/cards/setup-intent', 'post'), ('/rider/cards', 'post'), ('/trips', 'post'), ('/trips/{tripId}', 'patch')):
    assert 'card_attempts_blocked' in Pa[path][method]['description'], path
LK = CP['savedCardBrandLink']
assert LK['since'] == '0.18.226' and '"link"' in LK['rule'] and 'SavedCard.brand' in LK['rule']
assert 'brand "link"' in S['SavedCard']['properties']['brand']['description'], 'SavedCard.brand link'
for w in ('before its Stripe call', 'never two blocks', '2 minutes', 'OWN trip'):
    assert w.lower() in L['inFlight'].lower(), w
assert 'card_limits_invalid' in CP['errors'] and 'card_limits_invalid' in L['adminSetting']
print('v0.18.226 part card_limits ok')
