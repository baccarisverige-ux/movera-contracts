#!/usr/bin/env python3
# v0.18.258 (CRITICAL, L-REFUND-SAME-METHOD H4, decision 192, leading session via session A 2026-12-23 11:55/12:12): the method of a card refund on the rider's refund row.
import json, yaml
c = json.load(open('contract.json'))
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
api = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = api['components']['schemas']
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 258)
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.258 (' in md + ch
R = c['cardPayments']['refundDestinationCardRow']
m = R['method']
assert 'absent' in m['rule'] and 'card' in m['rule'] and 'apple_pay' in m['rule'] and 'google_pay' in m['rule']
assert m['title'] == {'en': '{amount} refunded to {method}.', 'sv': '{amount} har återbetalats till {method}.', 'fr': '{amount} remboursés sur {method}.'}
assert R['title']['en'] == '{amount} refunded to your card.', 'card keeps today\'s words'
assert m['names'] == {'apple_pay': 'Apple Pay', 'google_pay': 'Google Pay'}
p = S['RiderRefund']['properties']['paymentMethod']
assert p['allOf'][0]['$ref'].endswith('/PaymentMethod') and 'paymentMethod' not in S['RiderRefund'].get('required', [])
print('v0.18.258 refund method on the rider row: ok')
