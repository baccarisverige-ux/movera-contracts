#!/usr/bin/env python3
# v0.18.246: a push for a new chat message, off by default; every old text kept (textsBefore0_18_246).
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 246), 'version 0.18.246 or later'
for p, old in c['textsBefore0_18_246'].items():
    if p == 'note':
        continue
    o = c
    for k in p.split('.'):
        o = o[k]
    assert type(o) is type(old) and o != old, p
_y = yaml.safe_load(open('openapi.yaml'))
api = ' '.join(open('openapi.yaml', encoding='utf-8').read().split())
md, ch = open('CONTRACT.md', encoding='utf-8').read(), open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.246 (CHAT PUSH' in md + ch
assert '\nv0.18.239 (SUPPORT SAFETY' in ch and '\nv0.18.239 (SUPPORT SAFETY' not in md
# A push for a new chat message.
_ap = c['chat']['awayPush']
assert set(c['configDefaults']['chat']['awayPush']) == {'driver', 'rider'} and not any(c['configDefaults']['chat']['awayPush'].values())
assert (_ap['kind'], _ap['perRideSeconds'], _ap['notLaterThanMinutes']) == ('trip_message', 30, 10) and _ap['deepLink'] == {'rider': c['riderTripPush']['deepLink'], 'driver': c['driverTripPush']['deepLink']}
for _t in [_ap['texts']['title'], _ap['texts']['titleSupport'], *_ap['texts']['titleNoName'].values(), *_ap['texts']['body'].values(), *_ap['adminTexts'].values()]:
    assert set(_t) == {'en', 'sv', 'fr'} and all(_t.values())
assert all('{name}' in v for v in _ap['texts']['title'].values()) and _y['components']['schemas']['ChatSettings']['properties']['awayPush']['default'] == {'driver': False, 'rider': False}
assert 'within 2 minutes answers with the first ride' in c['bookLater']['sameAgain'] and 'within 2 minutes answers with the first ride' in _y['paths']['/trips']['post']['description']
# An invited number tells nothing.
_fi = c['driverOnboarding']['fleetInvitations']
_ca = _y['components']['schemas']['FleetInvitation']
assert _ca['properties']['cannotAccept']['enum'] == [k for k in _fi['cannotAcceptTexts'] if k != 'note'] and 'cannotAccept' not in _ca['required']
assert 'answers every number with the same 201' in _y['paths']['/driver/fleet/invite']['post']['description'] and '200 with it' not in _y['paths']['/driver/fleet/invite']['post']['description']
assert 'turns grey and KEEPS the last known place' in c['liveLocation']['send'] and 'treats a dot older' not in c['liveLocation']['send']
# The limit in the refusal; the chat push that is not built.
assert api.count('details ["max=<n>"]') >= 2 and all('details ["max=<n>"]' in x for x in (c['phoneDataToServer']['riderPlaces']['tooMany'], c['phoneDataToServer']['driverEmergencyContacts']['tooMany']))
assert 'refuses a value that is not off (400 invalid_document)' in _ap['notBuilt'] and 'one notice per ride AND kind' in _ap['web']
assert 'support.reply may take the alert (take only)' in c['alertDesk']['permissions']['ticketOpen'] and 'support.reply may take the alert (take only)' in api and c['alertDesk']['permissions']['act']['riders'] == 'riders.block'
assert 'stays open until the look on a real iPhone' in c['cardPayments']['walletSheet']['amount']
_lb = c['riderModeration']['limitedSession']
assert set(_lb['bookedRide']['open']) <= set(_lb['runningRide']['open']) and len(_lb['bookedRide']['open']) == 4 and _lb['bookedRide']['list']['query'] == {'kind': 'scheduled'}
assert all("also open for a blocked rider's own booked ride that has not started" in _y['paths'][r.split()[1]][r.split()[0].lower()]['description'] for r in _lb['bookedRide']['open'])
assert 'Without kind=scheduled: 403 account_suspended' in _y['paths']['/rider/trips']['get']['description']
assert "the neutral words, never 'cancelled'" in c['lifecycle0_18_50']['l7']['riderApp']
_dr = c['bookLater']['texts']['driverRefusals']
assert all(set(_dr[k]) >= {'en', 'sv', 'fr'} for k in _dr if k != 'note') and {'reservation_too_early', 'reservation_in_dispatch', 'reservations_off'} <= set(c['bookLater']['errors'])
assert all('{date}' in v and '{time}' in v for t in _lb['bookedRide']['cancelledByBlock']['texts'].values() for v in t.values())
assert '(the phone apps; the web may show it)' in _ap['tap']
assert _fi['dailyLimit']['perFleetIn24Hours'] == 20 and 'reason fleet_invite_limit' in _y['paths']['/driver/fleet/invite']['post']['description'] and all('{max}' in v for v in _fi['dailyLimit']['text'].values())
_cs = _y['components']['schemas']['CardPaymentState']['properties']
assert _cs['state']['enum'] == ['held', 'captured', 'released', 'debt', 'no_hold', 'never_charged'] and 'all holds of the ride together' in _cs['hold']['description']
assert all('before the driver joined' in c['cardPayments']['errors'][k] for k in ('nothing_for_company', 'holds_own_money'))
_cb = _lb['bookedRide']['cancelledByBlock']
assert _cb['reasonCode'] in c['cancelReasons']['system'] and _cb['kind'] in c['bookLater']['push']['kinds'] and any(t['command'] == _cb['command'] and t['actor'] == 'system' and t['to'] == 'cancelled_by_system' for t in c['transitions'])
assert c['bookLater']['push']['texts'][_cb['kind']]['body'] == _cb['texts']['paused'] and set(c['bookLater']['push']['kinds']) == set(c['bookLater']['push']['texts'])
assert 'the moment a fee ENDS' in c['priceDisplay']['cancelPreview']['rule']
assert 'while a card hold was open' in c['cardPayments']['errors']['payment_switch_limit'] and not any(ch.isdigit() for v in c['cardPayments']['errorTexts']['payment_switch_limit'].values() for ch in v)
assert c['bookLater']['push']['texts'][_cb['kind']]['title'] == c['riderTripPush']['texts']['trip_cancelled']['title'] and 'only when the hold is gone' in _cb['rule']
assert _ca['properties']['cannotAccept']['enum'][-1] == 'joined_other_fleet_since' and set(_fi['joinedOtherFleetSince']['acceptText']) == {'en', 'sv', 'fr'}
# Fable 1 guard (v0.18.246): while appPaymentMethods.since is 0.18.229, no method is ready yet.
_apm = c['appPaymentMethods']
if _apm['since'] == '0.18.229':
    _on = [f'{m}.{k}' for m, v in _apm['ready'].items() for k, r in v.items() if r is not False]
    assert not _on, f'appPaymentMethods.ready must stay false while since is 0.18.229: {_on}'
print('v0.18.246 chat push: ok')
