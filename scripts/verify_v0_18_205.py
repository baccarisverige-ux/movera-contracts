#!/usr/bin/env python3
# v0.18.205 (guest booking, "book for someone else"; Track B step 1): optional guestName on CreateTripRequest (ride now and
# booked ride), TripProjection (rider, driver, admin views and DriverTripHistoryItem), DriverReservation and Receipt;
# DispatchDocument.guestBooking { on, default true (owner) } feeding RiderAppConfig.features.guestBooking
# (contract.json#guestBooking, fixtures/guest_booking.json, openapi part 2190). Fails on main, passes here.
import json, re, unicodedata, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 205), 'version 0.18.205 or later'
G = c['guestBooking']
assert G['since'] == '0.18.205' and G['field'] == 'guestName' and G['error'] == {'status': 400, 'code': 'invalid_request', 'reason': 'invalid_guest_name'}
for k in ('note', 'requests', 'stored', 'price', 'immutable', 'idempotency', 'flag', 'driver', 'offer', 'calls', 'pin', 'history', 'receipt', 'privacy', 'deletion', 'admin', 'rider', 'server'):
    assert isinstance(G[k], str) and G[k], k
R = G['nameRules']
assert (R['minLength'], R['maxLength'], R['minLetters'], R['form']) == (2, 40, 2, 'NFC')
assert R['apostrophes'] == ['’', '‘', 'ʼ'] and 'never' in G['stored']
assert 'whether the flag is on or off' in G['flag'] and 'never refuse' in G['flag']
assert c['configDefaults']['guestBooking'] == {'on': True}, 'owner: on by default'
assert 'not part of the price' in G['price'] and 'conflict' in G['idempotency']
for w in ('analytics', 'logs', 'crash reports', 'notification'):
    assert w in G['privacy'], w
assert 'invalid_guest_name' in c['errors']['reason']
assert 'no name before' in G['offer'] and 'first name' in G['driver']

def norm(v):
    """The reference rule. Returns the stored value, None for absent, or raises ValueError (invalid_guest_name)."""
    if v is None: return None
    if not isinstance(v, str): raise ValueError('not a string')
    v = unicodedata.normalize('NFC', v)
    for a in R['apostrophes']: v = v.replace(a, "'")
    if any(ch in v for ch in '\r\n\t\v\f  '): raise ValueError('line break')
    v = re.sub(' +', ' ', v.strip(' '))
    if not (R['minLength'] <= len(v) <= R['maxLength']): raise ValueError('length')
    for ch in v:
        if ch in " -'": continue
        if unicodedata.category(ch)[0] not in 'LM': raise ValueError('character ' + repr(ch))
    if sum(unicodedata.category(ch)[0] == 'L' for ch in v) < R['minLetters']: raise ValueError('letters')
    return v
fx = json.load(open('fixtures/guest_booking.json'))
for a in fx['accepted']:
    assert norm(a['in']) == a['stored'], a
assert all(norm(x) is None for x in fx['absent'])
for x in fx['rejected']:
    try: norm(x)
    except ValueError: continue
    raise AssertionError('accepted: %r' % (x,))
need = {'Ali Omar', 'Åsa Lindqvist-Berg', 'José O’Neil', 'José O\'Neil'}
assert need <= {a['in'] for a in fx['accepted']} and any('؀' <= a['in'][0] <= 'ۿ' for a in fx['accepted'])
assert {len(a['stored']) for a in fx['accepted']} >= {2, 40} and {1, 41} <= {len(x) for x in fx['rejected'] if isinstance(x, str)}
assert any(not isinstance(x, str) for x in fx['rejected']) and '' in fx['rejected']

spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']
def gn(sc):
    p = sc['properties']['guestName']
    assert p['type'] == 'string' and p['minLength'] == 2 and p['maxLength'] == 40, p
    return p
req = S['CreateTripRequest']['properties']['guestName']
assert {x.get('type') for x in req['oneOf']} == {'string', 'null'} and 'guestName' not in S['CreateTripRequest']['required']
for n in ('TripProjection', 'Receipt', 'DriverReservation'):
    gn(S[n]); assert 'guestName' not in S[n].get('required', [])
assert 'guestName' not in S['Offer']['properties'] and 'guestName' not in S['QuoteRequest']['properties'] and 'guestName' not in S['Quote']['properties']
assert S['RiderSummary']['required'] == ['firstName'] and S['DriverReservation']['properties']['riderFirstName']['type'] == 'string'
assert 'calls and chat reach' in S['RiderSummary']['properties']['firstName']['description']
d = S['DispatchDocument']['properties']['guestBooking']
assert d['properties']['on']['default'] is True and d['required'] == ['on'] and d['additionalProperties'] is False
assert S['RiderAppConfig']['properties']['features']['properties']['guestBooking']['type'] == 'boolean'
# A guest trip and an ordinary trip against the schema property (empty string rejected).
p = S['TripProjection']['properties']['guestName']
def okname(v): return isinstance(v, str) and p['minLength'] <= len(v) <= p['maxLength']
assert okname('Ali Omar') and not okname('')
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and 'v0.18.205 (guest booking' in md + open('CHANGELOG.md', encoding='utf-8').read()  # v0.18.213: the v0.18.205 note moved to CHANGELOG.md
print('verify_v0_18_205: guest booking ok')
# Fable review of #240: DriverReservation.guestName only once accepted, as riderFirstName.
RG = G['reservationGate']
assert 'scope=accepted' in RG and 'scope=open' in RG and 'replaced' in RG and 'did not get it' in RG
dr = fx['driverReservation']
assert [x['shown'] for x in dr] == [True, False, False, False] and dr[0]['guestName'] and dr[0]['riderFirstName']
assert all('guestName' not in x for x in dr[1:])
assert RG in S['DriverReservation']['properties']['guestName']['description']
print('verify_v0_18_205: reservation gate ok')
# Fable review of #373: the deletion wording says what the server does; admin search by name with searchMatch.
assert 'clears guest_name' in G['deletion'] and 'rider_summary' in G['deletion'] and 'follows' not in G['deletion']
assert 'searchMatch' in G['search'] and 'accent-insensitive' in G['search']
assert S['TripProjection']['properties']['searchMatch']['enum'] == ['trip_id', 'phone', 'holder_name', 'guest_name']
assert 'searchMatch' not in S['TripProjection'].get('required', [])
print('verify_v0_18_205: search + deletion wording ok')
# Fable admin step: chat list marker and rating guest name.
assert S['AdminChatRow']['properties']['guestRide']['type'] == 'boolean' and 'guestRide' not in S['AdminChatRow'].get('required', [])
gn(S['AdminRating']); assert 'guestName' not in S['AdminRating'].get('required', [])
assert 'stays the account holder' in G['adminChatsRatings']
print('verify_v0_18_205: chats + ratings ok')
