#!/usr/bin/env python3
# v0.18.223 (owner 2026-12-13): the rider app's confirm button writes a whole SEK / EUR amount without ",00" ("231 kr");
# amounts with öre / cents keep them; every other place keeps moneyDisplay.wholeAmounts (v0.18.89); TND unchanged
# (contract.json#moneyDisplay.confirmButton, fixtures/money_confirm_button.json). Fails on main, passes here.
import json
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 223), 'version 0.18.223 or later'
md = c['moneyDisplay']
B = md['confirmButton']
assert B['since'] == '0.18.223' and B['currencies'] == ['SEK', 'EUR']
for k in ('note', 'where', 'rule', 'tnd', 'thousands', 'appWide', 'negative', 'server'):
    assert isinstance(B[k], str) and B[k], k
assert 'owner 2026-11-14' in md['wholeAmounts'] and md['examplesWhole'] == {'SEK': {'3500': '35,00 kr'}, 'EUR': {'800': '8,00 €'}, 'TND': {'5000': '5.000 DT'}}, 'wholeAmounts unchanged'
assert 'confirm button only' in B['where'] and 'Nowhere else' in B['where'] and 'Not app-wide' in B['appWide'] and 'exactly as every other place' in B['thousands']
assert md['formats']['SEK']['thousandsSeparator'] == md['formats']['EUR']['thousandsSeparator'] == md['formats']['TND']['thousandsSeparator'] == ' ' and 'already' in md['thousandsNote']
assert set(B['languages']) == {'sv', 'en', 'fr'} and len(set(B['languages'].values())) == 1
def fmt(minor, cur, place):
    f = md['formats'][cur]; d = f['decimals']
    whole, part = divmod(abs(minor), 10 ** d)
    sep = f.get('thousandsSeparator', '')
    head = f"{whole:,}".replace(',', sep) if sep else str(whole)
    if place == 'confirmButton' and cur in B['currencies'] and part == 0:
        return f['pattern'].replace('{amount}', head)
    return f['pattern'].replace('{amount}', f"{head}{f['decimalSign']}{part:0{d}d}")
for cur, ex in B['examples'].items():
    for minor, text in ex.items():
        assert fmt(int(minor), cur, 'confirmButton') == text, (cur, minor, text)
fx = json.load(open('fixtures/money_confirm_button.json'))
places = set()
for case in fx['cases']:
    a = case['amount']; places.add(case['place'])
    assert fmt(a['amountMinor'], a['currency'], case['place']) == case['text'], case
    if case['place'] != 'confirmButton' and a['currency'] in ('SEK', 'EUR'):
        assert case['text'].endswith(('kr', '€')) and md['formats'][a['currency']]['decimalSign'] in case['text'], 'wholeAmounts elsewhere'
assert places == {'confirmButton', 'categoryRow', 'receipt', 'push'} and len(fx['cases']) >= 60
assert any(x['text'] == '1 234,50 kr' for x in fx['cases']) and any(x['text'] == '1 234 kr' and x['place'] == 'confirmButton' for x in fx['cases'])
mdt = open('CONTRACT.md', encoding='utf-8').read()
assert mdt.startswith('# Movera shared contract v' + c['version']) and '\nv0.18.223 (whole amounts on the confirm button' in mdt + open('CHANGELOG.md', encoding='utf-8').read()
assert mdt.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('verify_v0_18_223: whole amounts on the confirm button ok')
