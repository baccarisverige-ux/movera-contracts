#!/usr/bin/env python3
"""v0.18.316: a new saved card gets the daily tries of an unpaid ride (debtWallet.newCard); an erased rider's Apple Pay /
Google Pay debt keeps the 14 days (erasedRider.walletRide); a wallet is never charged automatically. Words and fixtures."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 316), c['version']
P, D = c['cardPayments'], c['debtWallet']
N, W = D['newCard'], P['walletNeverAutomatic']
assert set(N) == {'since', 'note', 'which', 'limits', 'again', 'notices', 'askLawyer'}
for k, words in {'which': ('newest saved card', "else to the ride's own card", 'never tried'), 'limits': ('all cards of the debt together', 'gets no daily try'),
                 'again': ('open again', 'removes the new card', 'as before'), 'askLawyer': ('any amount you still owe after a ride', 'before card payments are switched on')}.items():
    for t in words:
        assert t in N[k], (k, t)
assert 'any amount you still owe after a ride' in P['consentTexts']['en']
assert 'A later version may' not in W['note'] and 'in no later version either' in W['note']
assert 'must be solved before Apple Pay or Google Pay is switched on' in W['nextRideOpen']['note'] and len(W['nextRideOpen']['askLawyer']) == 2
assert P['walletAgreement'].get('required') is False, 'the wallet agreement stays off'
assert D['erasedRider']['writeOffDays'] == 14 and 'only by (d)' in D['erasedRider']['walletRide']
fx = json.load(open('fixtures/card_debt_wallet.json', encoding='utf-8'))
def daily_card(x):
    if x['tries'] >= x['maxTries']:
        return None
    return next((pm for pm in x['added'] + [x['own']] if pm is not None and pm not in x['stopped']), None)
for x in fx['newCard']['cases']:
    assert daily_card(x) == x['expect'], x['id']
assert {x['id'] for x in fx['newCard']['cases']} >= {'new-card-first', 'new-card-stopped-back-to-own', 'eight-used', 'wallet-ride-new-card', 'wallet-ride-no-card'}
assert sum(1 for x in fx['erasedWriteOff']['cases'] if x.get('waitsForRider')) == 3
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert N['again'] in o['paths']['/rider/cards']['post']['description']
assert N['which'] in o['components']['schemas']['CardDebt']['properties']['nextRetryAt']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.316 (NEW CARD FOR AN UNPAID RIDE' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.316 a new saved card gets the daily tries of an unpaid ride: ok')
