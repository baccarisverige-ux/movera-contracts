#!/usr/bin/env python3
# v0.18.245 (Fable 1): the next texts, one new reason value (payout_goes_to_company) and one optional field (RiderRefund.cardRefund); every old text kept (textsBefore0_18_245).
import json
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 245), 'version 0.18.245 or later'
B = c['textsBefore0_18_245']
for p, old in B.items():
    if p == 'note':
        continue
    o = c
    for k in p.split('.'):
        o = o[k]
    assert type(o) is type(old) and o != old, p
P, L, I = c['cardPayments'], c['longRide'], c['driverOnboarding']['identityCheck']
api = ' '.join(open('openapi.yaml', encoding='utf-8').read().split())
md, ch = open('CONTRACT.md', encoding='utf-8').read(), open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.245 (NEXT TEXTS' in md + ch
_k = '\nv0.18.238 (CREDIT NOTE FOR EVERY REFUND'
assert _k in ch and _k not in md and 'the v0.18.238 CREDIT NOTE note moved in v0.18.245' in md
# A refund of Movera credit.
for t in (P['refundDestinationCard'], c['debtModel']['refunds'], c['finish']['refund']['existing'], api):
    assert 'a refund row with destination wallet, no choices. Real money goes back first' in t and 'One refund is up to three rows (card, paid in the car, credit); each has its own credit note.' in t
assert 'the rest (destination null' not in P['refundDestinationCard'] and 'there are TWO rows' not in P['refundDestinationCard']
assert '`choices` is only wallet; Swish or bank: 400 invalid_request, reason method_not_available.' in P['refundDestinationCard'] and 'only with credit: only wallet.' in api
# A raised offer on a card ride.
for t in (c['dispatch']['raisePrice']['note'], P['routeChangeHold'], api):
    assert 'the extra hold is placed before the raise is saved' in t and 'Another amount = a new hold, the waiting one is cancelled.' in t
assert 'no change without the hold' in P['routeChangeHold']
import yaml
_y = yaml.safe_load(open('openapi.yaml'))
assert '402' in _y['paths']['/trips/{tripId}/raise-price']['post']['responses']
assert c['statusWords']['families']['ticketStatus']['resolved'] == {'sv': 'Löst', 'fr': 'Résolu', 'en': 'Solved'} and 'resolved' in c['ticketStatus']['values']
assert 'the VAT rule for the line `delay` cannot be removed while a zone of the country is On.' in L['price']['line']
assert 'a waiting scan alone never causes a reminder; a missing or rejected paper still does.' in c['driverOnboarding']['signUpReminders']['note']
assert c['pickupWaiting']['headingCheck']['notHeadingNotice']['title']['sv'] == 'Du kör inte mot resenären'
# The app proof of the identity check.
A = I['attestation']
for k, want in (('iosFirst', ['platform', 'keyId', 'attestation']), ('iosLater', ['platform', 'keyId', 'assertion']), ('android', ['platform', 'token'])):
    t = A['shapes'][k]
    assert list(json.loads(t[t.index('{'):])) == want, k
assert 'movera-identity-scan|<sessionId>|<hash 1>|<hash 2>|...' in A['signed'] and 'without =, is the nonce' in A['signed'] and '62 characters' in A['sessionId']
assert 'Google does not answer = identity_no_answer, not counted' in A['server'] and 'at most 5 in 30 days' in A['appRules'][0]
assert I['defaults']['attestationMaxBytes'] == 16 * 1024 and 'or Google gave no answer' in I['errors']['identity_no_answer'] and A['signed'] in api
# A company's money: the one new reason value.
assert P['errors']['payout_goes_to_company'].startswith('409 conflict: ')
for q in ('/admin/payouts/{payoutId}/paid', '/driver/payout-account/onboarding-link'):
    assert q in P['errors']['payout_goes_to_company'] and 'payout_goes_to_company' in _y['paths'][q]['post']['description'] and '409' in _y['paths'][q]['post']['responses'], q
# Longer ride: three rider texts.
for k, ph in (('bankSaidNo', '{agreed}'), ('closed', '{agreed}'), ('accepted', '{max}')):
    assert set(L['texts'][k]) == {'en', 'sv', 'fr'} and all(ph in t for t in L['texts'][k].values()), k
assert 'a route without a ride id that is added to `open` opens for blocked riders by itself' in c['riderModeration']['limitedSession']['runningRide']['rule']
assert 'Sent again without paymentIntentId, the server also finds its own waiting hold for this route price. A refused extra hold may be tried again with the same price (a new key).' in P['routeChangeHold'] and 'repeats PATCH /trips/{tripId} { expectedVersion, routeQuoteId, paymentIntentId }' in P['routeChangeHold']
assert 'was never charged: a refund gives back only the credit that was used, as credit.' in P['refundDestinationCard']
# The card refund row.
_r = _y['components']['schemas']['RiderRefund']
assert 'cardRefund' in _r['properties'] and 'cardRefund' not in _r['required'] and _y['components']['schemas']['RiderCardRefund']['properties']['state']['enum'] == ['on_its_way', 'sent', 'failed', 'not_charged']
assert set(P['webhooks']['events']['platform']) - set(B['cardPayments.webhooks.events.platform']) == {'refund.updated'}
assert "never says 'refunded'" in P['refundDestinationCardRow']['cardRefund'] and 'may still become failed' in P['refundDestinationCardRow']['cardRefund']
# Credit notes: the list and the route of v0.18.238 are there; not sent = unknown.
assert 'refundedBeforeMinor not sent = unknown, never 0' in c['sellerDetails']['invoice']['creditNotes'] and 'not sent = unknown, never 0.' in api
assert 'creditNotes' in _y['components']['schemas']['Receipt']['properties'] and 'get' in _y['paths']['/trips/{tripId}/credit-notes/{creditNoteId}.pdf']
assert set(c['sellerDetails']['texts']['invoice']['creditNoteFailed']) == {'en', 'sv', 'fr'}
assert c['pricing']['cleaningFeeMax']['maxMinor'] == {'SEK': 200000, 'EUR': 15000} and '2,000 kr in Sweden (SEK) and 150 EUR in France' in api
assert all(z['fees']['cleaningFee'] <= {'SE': 200000, 'FR': 15000}.get(k, z['fees']['cleaningFee']) for k, z in c['configDefaults']['pricing']['countries'].items() if isinstance(z.get('fees', {}).get('cleaningFee'), int))
assert 'before the rider CHANGES the payment' in c['debtWallet']['quoteLineOnChange'] and 'Wallet.cardDebt.total' in c['debtWallet']['quoteLineOnChange']
assert {'en', 'sv', 'fr', 'note'} == set(P['holdShownCredit']) and 'holdShownCredit is shown in its place' in P['holdShown']
# Which debt state shows which text.
W = c['debtWallet']
for r in W['stateTexts']['rows']:
    a, b = r['text'].split('.')
    assert set(W[a][b]) == {'en', 'sv', 'fr'}, r
assert 'null today; filled from a later server version' in api and len(W['stateTexts']['rows']) == 5 and 'max_tries' not in W['hardStopDeclineCodes'] and not set(W['offSessionStopDeclineCodes']) & set(W['hardStopDeclineCodes'] + W['hardStopAdviceCodes'])
assert 'movera-driver://stripe-redirect' in c['appPaymentMethods']['redirect'] and 'movera-rider://safepay' in c['appPaymentMethods']['redirect']
assert c['dispatch']['radarListMax']['max'] == 8 and "the zone's offers.radarApp.full (default 8)" in c['dispatch']['radarListMax']['rule']
assert all('A hold was %s outside the server' % w in P['moneyEvents'] for w in ('captured', 'cancelled'))
# The raised offer: asked only from apps on this version.
_n = c['dispatch']['raisePrice']['note']
assert "an older app's raise is saved without a hold, as before" in _n and 'only a route change sends the id back' in _n and _n.split('v0.18.245, ')[1] in _y['paths']['/trips/{tripId}/raise-price']['post']['description']
# A card refund: its real amount, on Refund too, and a failed one.
_s = _y['components']['schemas']
assert _s['RiderCardRefund']['required'] == ['state'] and 'amount' in _s['RiderCardRefund']['properties'] and 'cardRefund' in _s['Refund']['properties'] and 'cardRefund' not in _s['Refund']['required']
assert 'never sent to the card again' in P['cardRefundFailed'] and 'left out = the whole row' in P['refundDestinationCardRow']['cardRefund'] and 'only on a row with destination card' not in api
# Why a driver's payouts are paused.
_a = _y['components']['schemas']['DriverPayoutAccount']
assert 'payoutPause' in _a['properties'] and 'payoutPause' not in _a['required'] and _y['components']['schemas']['DriverPayoutPause']['properties']['reason']['enum'] == ['left_company', 'admin']
assert 'null while payouts are paused' in _a['properties']['nextPayoutAt']['description'] and "admin's own words are never sent" in P['payoutPause']
assert 'while payouts are paused' in _a['properties']['heldBalance']['description']
# Identity check: the rejected line and the iPhone key.
assert 'else rejected always wins' in I['line']['order'][1] and I['line']['order'][0] == B['driverOnboarding.identityCheck.line.order'][0] and len(I['line']['order']) == 5
assert 'After a FIRST proof, every outcome other than ready or retry' in I['attestation']['appRules'][0] and I['attestation']['appRules'][0] in api
# Longer ride: before On.
assert 'neverCategories' in _y['components']['schemas']['LongRideSettings']['properties'] and 'neverCategories' in L['settings'] and 'neverCategories' not in c['configDefaults']['longRide']
assert 'no usable VAT rule for the line `delay`' in L['settings']['save'] and L['rule']['never'][:3] == B['longRide.rule.never'] and len(L['rule']['never']) == 4
assert all(set(t) == {'en', 'sv', 'fr'} for k, t in L['adminTexts'].items() if k != 'note') and len(L['adminTexts']) == 5
assert 'texts.closed' in L['refusals']['409 long_ride_not_open'] and 'texts.bankSaidNo' in L['refusals']['402 payment_declined'] and 'adminTexts.superAdminOnly' in L['refusals']['403 super_admin_only']
assert 'delay' in c['fareLines']['rider'] and 'delay' in c['driverTripDetails']['lineGroups']['base'] and 'every total stays right' in L['driverLine'] and set(L['texts']['line']) == {'en', 'sv', 'fr'}
# A blocked rider's going ride.
_rr = c['riderModeration']['limitedSession']['runningRide']
assert len(_rr['open']) == 24 and 'POST /trips/{tripId}/cancel-reason' not in _rr['open'] and _rr['open'][:13] == B['riderModeration.limitedSession.runningRide.open'] and 'never shows a button that the server refuses' in _rr['openSince0_18_245']
for _r in _rr['open']:
    _m, _u = _r.split(' ')
    assert _y['paths'][_u][_m.lower()]['x-limited-session'] == 'running-ride', _r
# wallet_no_higher_price.
assert set(P['errorTexts']['wallet_no_higher_price']) == {'en', 'sv', 'fr'} and all('{wallet}' in t for t in P['errorTexts']['wallet_no_higher_price'].values())
for _u, _m in (('/trips/{tripId}/raise-price', 'post'), ('/trips/{tripId}', 'patch')):
    assert 'wallet_no_higher_price' in _y['paths'][_u][_m]['responses']['402']['description'] and P['errors']['wallet_no_higher_price'] in _y['paths'][_u][_m]['description']
assert 'gets NO movera_credit entry on a card ride' in c['promotions']['movedToCard'] and 'promotions.movedToCard' in c['moveraCredit']['rule']
assert 'route-quote' in c['airportPickup']['validation'] and 'airport_point_invalid' in _y['paths']['/trips/{tripId}/route-quote']['post']['description']
# A company paid outside, and the driver's words.
assert P['companyPaidByHand'] in _y['paths']['/admin/payouts/{payoutId}/paid']['post']['description'] and 'no payout notice is sent' in P['companyPaidByHand']
assert set(P['errorTexts']['payout_goes_to_company']) == {'en', 'sv', 'fr'} and 'driver app only' in P['errorTextsRule']
# A failed card refund: rows and words.
assert 'never becomes the rider\'s to choose' in P['cardRefundFailed'] and P['cardRefundFailed'] in _y['paths']['/rider/refunds/{refundId}/destination']['post']['description']
assert all('{amount}' in t for t in P['cardRefundFailedPush']['body'].values()) and all(set(t) == {'en', 'sv', 'fr'} for t in (P['cardRefundFailedPush']['title'], P['cardRefundFailedPush']['body'], P['refundDestinationCardRow']['rest']))
assert 'to credit at once' in c['finish']['refund']['reasons']['rule'] and 'no way to charge it is built yet' in c['pricing']['notInFormula']
assert 'A ride with that line and no rule cannot get an invoice (409); this cannot arise while the rule above holds.' in L['price']['line'] and 'Mode on is refused while the country has no rule' in L['price']['line']
assert 'What was driven before is never counted' in L['rule']['plan'] and 'only the delay AFTER the change is paid' in L['price']['final'] and 'never added on top' in L['driverLine'] and set(L['driverLineTexts']) == {'en', 'sv', 'fr'}
assert all(L['texts']['line'][l] in L['adminTexts']['vatRuleMissing'][l] for l in ('en', 'sv', 'fr'))
# What the driver reads while payouts are paused.
_pp = P['payoutPauseTexts']
assert set(_pp) == {'note', 'pausedLeftCompany', 'pausedByMovera', 'toCompany', 'toCompanyNamed', 'leaveQuestion'} and all(set(v) == {'en', 'sv', 'fr'} for k, v in _pp.items() if k != 'note')
assert all('{name}' in v for k in ('toCompanyNamed', 'leaveQuestion') for v in _pp[k].values())
assert 'while driving 2, while standing 8 = the standard values' in c['dispatch']['radarListMax']['rule'] and '10' in json.dumps(c['driverMotion'])
# The last texts.
assert (P['cardRefundFailedPush']['kind'], P['cardRefundFailedPush']['deepLink']) == ('refund', 'movera://trips/{tripId}/receipt') and 'details ["company"]' in P['companyPaidByHand']
assert 'never the old road' in c['liveTraffic']['calls']['pickupMoved'] and 'the stops or the price change' in c['adminLiveEvents']['types']['trip.changed']['when']
# A push for a new chat message.
_ap = c['chat']['awayPush']
assert set(c['configDefaults']['chat']['awayPush']) == {'driver', 'rider'} and not any(c['configDefaults']['chat']['awayPush'].values())
assert (_ap['kind'], _ap['perRideSeconds'], _ap['notLaterThanMinutes']) == ('trip_message', 30, 10) and _ap['deepLink'] == {'rider': c['riderTripPush']['deepLink'], 'driver': c['driverTripPush']['deepLink']}
for _t in [_ap['texts']['title'], _ap['texts']['titleSupport'], *_ap['texts']['titleNoName'].values(), *_ap['texts']['body'].values(), *_ap['adminTexts'].values()]:
    assert set(_t) == {'en', 'sv', 'fr'} and all(_t.values())
assert all('{name}' in v for v in _ap['texts']['title'].values()) and _y['components']['schemas']['ChatSettings']['properties']['awayPush']['default'] == {'driver': False, 'rider': False}
# The last words before closing.
assert all(k in P['errors'] and k in P['companyPaidByHand'] and k in api for k in ('nothing_for_company', 'holds_own_money'))
assert 'when the ride already has a hold on its card' in P['cardTestingLimits']['notCounted'] and 'when the ride has no hold on its card yet' in P['cardTestingLimits']['counts']
assert '« Demander à un chauffeur au plus »' in c['dispatchReoffer']['texts']['fr']['combine']
print('v0.18.245 next texts: ok')
