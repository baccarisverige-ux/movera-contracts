#!/usr/bin/env python3
# v0.18.252: one additive step (JOBS-2026-12-23, session D): callsOn (L-CALLS-HIDDEN), the photo list
# (L-PHOTOS-LIST-SERVER), the refused payment change (L-SWITCH-DECLINED-WORDS), test phones (L-TEST-PHONES-SHARED).
import json, re
c = json.load(open('contract.json'))
o = json.load(open('contract.json'))
api = open('openapi.yaml', encoding='utf-8').read()
md = open('CONTRACT.md', encoding='utf-8').read()
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 252), 'version 0.18.252 or later'
assert '\nv0.18.252 (' in md
# L-CALLS-HIDDEN
co = c['inAppCalls']['callsOn']
assert 'TripProjection.callsOn' in co and 'calls_off' in co and 'POST /offers/{offerId}/accept' in co and 'Absent' in co
assert re.search(r'\n        callsOn:\n          type: boolean', api), 'TripProjection.callsOn in openapi'
print('v0.18.252 callsOn: ok')
# L-PHOTOS-LIST-SERVER
pl = c['driverOnboarding']['reminders']['photosList']
assert 'DriverReminder.documentTypes' in pl and 'vehicle_photos_needed' in pl and 'stay the first' in pl
assert 'documentTypes' in c['driverOnboarding']['reminders']['kinds']['vehicle_photos_needed']
import yaml
dr = yaml.safe_load(api)['components']['schemas']['DriverReminder']['properties']
assert dr['documentTypes']['type'] == 'array' and dr['documentTypes']['items'] == {'$ref': '#/components/schemas/DocumentType'}
print('v0.18.252 photo list: ok')
for p, old in c['textsBefore0_18_252'].items():
    if p == 'note':
        continue
    x = c
    for k in p.split('.'):
        x = x[k]
    assert isinstance(x, str) and x.startswith(old) and x != old, p  # Rule 21
# L-SWITCH-DECLINED-WORDS
sd = c['cardPayments']['switchDeclined']
assert sd['en'] == 'Your ride keeps its payment method.' and '402' in sd['rule'] and 'payment_declined' in sd['rule'] and 'PATCH /trips/{tripId}' in sd['rule']
print('v0.18.252 switch declined: ok')
# L-TEST-PHONES-SHARED: every Swedish mobile number in the test files is in the range reserved for fiction
# (070-174 06 00 to 070-174 06 99), in any written form.
import glob
pat = re.compile(r'(?<![\d])(?:\+46|0046|46)?\s?\(?0?\)?\s?7[02369][\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}(?![\d])')
bad = []
for f in sorted(glob.glob('fixtures/**/*.json', recursive=True)):
    for m in pat.finditer(open(f, encoding='utf-8').read()):
        digits = re.sub(r'\D', '', m.group(0))
        local = digits[-9:]
        if not local.startswith('7017406'):
            bad.append((f, m.group(0)))
assert not bad, bad[:5]
print('v0.18.252 test phones: ok')
# ANSWERS-D 01:03 (L-RESCHEDULE-HOLD): a booked card ride changed to a dearer ride can answer 402, as booking does
ch = c['bookLater']['rider']['changeCardHold']
assert '402' in ch and 'payment_declined' in ch and 'payment_action_required' in ch and 'POST /trips/{tripId}/reschedule' in ch and 'nothing changes' in ch
r402 = yaml.safe_load(api)['paths']['/trips/{tripId}/reschedule']['post']['responses']['402']
assert 'payment_declined' in r402['description'] and 'payment_action_required' in r402['description']
print('v0.18.252 booked change card hold: ok')
# ANSWERS-D 01:22: (1) the reschedule 402 also lists wallet_no_higher_price; (2) L-HOLD-SUM
assert 'wallet_no_higher_price' in ch and 'wallet_no_higher_price' in r402['description']
assert 'POST /trips/{tripId}/reschedule' in c['cardPayments']['errors']['wallet_no_higher_price']
hs = c['cardPayments']['holdShown']
assert 'L-HOLD-SUM' in hs and 'the sum of everything held on the card now' in hs
print('v0.18.252 wallet and hold sum: ok')
# OWNER DECISION 122 (L-REHOLD-SILENT): a refused new hold of a booked card ride
rr = c['cardPayments']['renewalRefused']
for k in ('rule', 'state', 'news', 'payInCar', 'underTwoHours', 'secondRefused', 'bankCheck', 'noPayInCar', 'lateHold', 'once', 'texts'):  # words given 03:12
    assert k in rr, k
assert 'never cancelled' in rr['rule'] and 'same price' in rr['payInCar'] and '2 hours' in rr['rule']
cr = yaml.safe_load(api)['components']['schemas']['TripProjection']['properties']['cardRenewal']
assert set(cr['required']) == {'state', 'payInCarAt'} and cr['properties']['state']['enum'] == ['refused', 'confirm_needed', 'moved_to_pay_in_car']
assert 'card_renewal_refused' in rr['news'] and 'card_renewal_pay_in_car' in rr['payInCar']
assert 'decision 122' in c['cardPayments']['holdRenewal']
print('v0.18.252 decision 122: ok')
# Leading 01:29: switchDeclined sv/fr; occurredAt in the ride push data; a time on the call push
assert sd['sv'] == 'Din resa behåller sitt betalsätt.' and sd['fr'] == 'Votre course garde son moyen de paiement.'
assert 'data { tripId, moment, occurredAt }' in c['riderTripPush']['note']
assert 'occurredAt' in c['inAppCalls']['push']['when'] and 'serverTime' in c['inAppCalls']['push']['when']
print('v0.18.252 push times and words: ok')
# Leading 03:12: the words of decision 122
t = rr['texts']
assert t['card_renewal_refused']['title']['sv'] == 'Ditt kort nekades' and '{time}' in t['card_renewal_refused']['body']['fr']
assert t['card_renewal_pay_in_car']['body']['en'] == 'Your card was refused. Your ride stays booked, at the same price.'
assert t['driver_rider_pays_in_car']['body']['sv'] == 'Ta emot {amount} när resan är slut.'
assert t['confirm_needed']['button']['fr'] == 'Confirmer la carte'
assert 'rider_pays_in_car' in rr['driverNotice'] and 'renewal_refused' in rr['noPayInCar'] and 'wordsMissing' not in rr
print('v0.18.252 decision 122 words: ok')
