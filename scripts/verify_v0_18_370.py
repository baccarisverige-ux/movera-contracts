#!/usr/bin/env python3
"""v0.18.370 (job TEN OF TEN, owner 2027-01-01): the rider's cancel may say which fee he was shown and is refused when the
fee of now is higher. Optional; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
y = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 370), c['version']
d = y['components']['schemas']['CancelCommand']
field = d['properties']['shownFee']
assert field['allOf'][0] == {'$ref': '#/components/schemas/Money'} and field['allOf'][1]['properties']['amountMinor']['minimum'] == 0
assert d['required'] == ['expectedVersion', 'reasonCode'], 'optional: an older app leaves it out'
assert 'shownFee' not in json.dumps(y['components']['schemas']['AdminCancelCommand']), 'the rider only'
rule = c['priceDisplay']['cancelPreview']['shownFee']
for words in ('v0.18.370', 'optional shownFee', '409 conflict, reason cancel_fee_changed', 'Nothing is cancelled and nothing is charged', 'The same or a lower fee', 'Without shownFee (older apps) the cancel works as before', 'No tolerance', 'In this refusal only, cancelPreview.feeNow and kind are always sent', 'every other projection keeps its rule'):
    assert words in rule, words
assert 'conflict' in c['errors']['codes'] and 'cancel_fee_changed' in c['errors']['reason']
for path in ('/trips/{tripId}/cancel', '/rides/{rideId}/cancel'):
    post = y['paths'][path]['post']
    assert 'cancel_fee_changed' in post['description'] and '409' in post['responses'], path
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.370 (' in md and 'contract.json#priceDisplay.cancelPreview.shownFee' in md
print('v0.18.370 ok')
