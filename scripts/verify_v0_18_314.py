#!/usr/bin/env python3
"""v0.18.314: an Apple Pay or Google Pay payment is never charged or held automatically
(cardPayments.walletNeverAutomatic): the rest at the end is the debt, a booked ride's new hold is asked of the rider, no
daily or next-ride try. A saved card as before. Words only; off stays off. X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 314), c['version']
P, D = c['cardPayments'], c['debtWallet']
W = P['walletNeverAutomatic']
assert set(W) == {'since', 'note', 'rule', 'end', 'renewal', 'debt', 'card'}
for k, words in {'rule': ('not the rest at the end', 'not the daily try', 'so it means no', 'finished under its own key'),
                 'end': ('at most the final price', 'no charge try'), 'renewal': ('confirm_needed', 'paid in the car from 2 hours'),
                 'debt': ('status next_payment with no stopReason', 'nextRetryAt null', 'Pay now', 'takes no debt'), 'card': ('exactly as before',)}.items():
    for t in words:
        assert t in W[k], (k, t)
V = 'v0.18.314 (cardPayments.walletNeverAutomatic): '
for t in (P['walletAgreement']['offSession'], P['walletAgreement']['requiredNote'], P['holdRenewal'], D['endOfRide'], D['dailyRetry'], D['nextRide']):
    assert V in t, t[-120:]
assert P['walletAgreement'].get('required') is False, 'the wallet agreement stays off'
# The debt's state fits no row of stateTexts, so no app promises another try.
rows = [r['when'] for r in D['stateTexts']['rows']]
assert not any('next_payment' in w for w in rows) and 'never a promise to try again' in D['stateTexts']['note']
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert W['debt'] in o['paths']['/rider/card-debts/{tripId}/pay']['post']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
assert 'v0.18.314 (WALLET NEVER AUTOMATIC' in md + open('CHANGELOG.md', encoding='utf-8').read()
print("v0.18.314 a wallet payment is never charged automatically: ok")
