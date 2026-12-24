#!/usr/bin/env python3
"""v0.18.266 (leading 2026-12-24 06:23; 3B's words claude/acct3-b-contract-sentences abdb00b): two added keys, words only,
nothing new on the wire. priceChangeAsk.comparesWhatShePays (ledger row 1002, server 803bbe75) and
driverOnboarding.fleetInvitations.notLinked (ledger row 928, server #465). priceChangeAsk.rule keeps its text and gains one
sentence. The sv/fr words of notLinked are read by L."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 266), c['version']
pa = c['priceChangeAsk']
# priceChangeAsk.rule as it stood at 0.18.265 (d8d83e25), written here so a clone without history checks it too.
old = "With agreedQuoteId the server compares total_minor of the fresh quote (quoteId) with the agreed quote on minor units: fresh < agreed or equal → booked at the fresh total; fresh > agreed and priceAccepted is not true → 409 conflict reason price_changed_ask, nothing booked, the fresh quote stays unused; fresh > agreed with priceAccepted true → booked at the fresh total."
assert pa['rule'].startswith(old) and pa['rule'] != old, 'the old rule text is kept, one sentence added'
assert 'comparesWhatShePays' in pa['rule'][len(old):]
cw = pa['comparesWhatShePays']
assert cw.startswith('v0.18.266') and 'NEXT version' not in cw
for w in ('total_minor less Movera', 'price_changed_ask', 'priceAccepted', 'Without a discount on either quote nothing changes'):
    assert w in cw, w
nl = c['driverOnboarding']['fleetInvitations']['notLinked']
assert nl['rule'].startswith('v0.18.266') and 'NEXT version' not in nl['rule']
for w in ('409 conflict', 'invitation_not_linked', 'nothing changes', 'driver_not_signed_up'):
    assert w in nl['rule'], w
assert set(nl['acceptText']) == {'en', 'sv', 'fr'}
assert nl['acceptText']['en'] == 'This invitation can no longer be accepted: it was sent when the driver could not join this fleet. The fleet\'s owner must invite the driver again.'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
print('v0.18.266 two word keys (rows 928, 1002): ok')
