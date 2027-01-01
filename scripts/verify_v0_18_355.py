#!/usr/bin/env python3
"""v0.18.355 (job TEN OF TEN, owner 2027-01-01): the highest prices the server refuses. Words only; X-Api-Version 0.5."""
import json
import yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 355), c['version']
p = c['pricing']['priceMax']
for w in ('v0.18.355', 'reason invalid_document', 'already live in the zone', 'only a new or changed price above the highest is refused', 'never stop on it'):
    assert w in p['note'], w
assert set(p['maxMinor']) == {'SEK', 'EUR', 'TND'}
schemas = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))['components']['schemas']
for currency, m in p['maxMinor'].items():
    # Every limited field is a real one of the pricing document.
    category = dict(m['categories'])
    waiting = category.pop('waiting')
    assert set(category) <= set(schemas['CategoryPricing']['properties']), currency
    assert set(waiting) == {'perMin', 'noShowFee'} <= set(schemas['CategoryPricingWaiting']['properties']), currency
    assert set(m['fees']) <= set(schemas['PricingFees']['properties']), currency
    numbers = [*category.values(), *waiting.values(), *m['fees'].values(), m['fixedRoute']]
    assert len(numbers) == 14 and all(isinstance(n, int) and n > 0 for n in numbers), currency
assert p['maxMinor']['SEK']['categories']['base'] == 100000 and p['maxMinor']['EUR']['categories']['perKm'] == 950 and p['maxMinor']['TND']['fixedRoute'] == 6000000
assert 'cleaningFee' not in p['maxMinor']['SEK']['fees'] and c['pricing']['cleaningFeeMax']['maxMinor'] == {'SEK': 200000, 'EUR': 15000}
for name in ('CategoryPricing', 'PricingFees', 'FixedRoute'):
    assert 'contract.json#pricing.priceMax' in schemas[name]['description'], name
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.355 (' in md and 'contract.json#pricing.priceMax' in md
print('v0.18.355 ok')
