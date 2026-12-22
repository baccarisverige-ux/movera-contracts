#!/usr/bin/env python3
# v0.18.234 (small rest, owner 2026-12-22): system:under_minimum and CardMoneyOverview.writtenOff.
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 234), 'version 0.18.234 or later'
E = c['debtWallet']['erasedRider']
assert 'system:under_minimum' in E['adminView'] and 'system:erased_rider' in E['adminView']
assert E['adminViewBefore0_18_234'].startswith('Replaced in v0.18.234') and 'under_minimum' not in E['adminViewBefore0_18_234']
O = yaml.safe_load(open('openapi.yaml'))['components']['schemas']['CardMoneyOverview']
W = O['properties']['writtenOff']
assert 'writtenOff' not in O['required'] and W['type'] == 'array'
assert W['items']['required'] == ['currency', 'reason', 'count', 'amount'] and W['items']['properties']['reason']['enum'] == ['erased_rider', 'under_minimum']
assert W['items']['properties']['amount']['$ref'] == '#/components/schemas/Money' and 'newest 200' in W['description']
assert 'system:under_minimum' in O['properties']['debts']['items']['properties']['writtenOffBy']['description']
md, ch = open('CONTRACT.md', encoding='utf-8').read(), open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and md.count('\n') <= 1500 and '\nv0.18.234 (SMALL REST' in md + ch
_k = '\nv0.18.226 (payment builder P1'
assert _k in ch and _k not in md and 'note moved in v0.18.234' in md
print('v0.18.234 small rest: ok')
