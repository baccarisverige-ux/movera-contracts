#!/usr/bin/env python3
"""v0.18.369 (job TEN OF TEN, owner 2027-01-01): every amount of a settings document is in the document's currency. Words only; X-Api-Version 0.5."""
import json
import yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 369), c['version']
note = c['configDocs']['oneCurrency']
for w in ('v0.18.369', 'country_rules, rider_app_config and driver_app_config', 'reason invalid_document', 'tip buttons, raise steps and waiting terms', 'no cancel fee', 'no pickup pay', "the country's default"):
    assert w in note, w
schemas = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))['components']['schemas']
for name in ('CountryRules', 'RiderAppConfig', 'DriverAppConfig'):
    assert 'currency' in schemas[name]['required'] and 'contract.json#configDocs.oneCurrency' in schemas[name]['description'], name
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.369 (' in md and 'contract.json#configDocs.oneCurrency' in md
# The contract's own defaults hold no other currency.
for country, d in c['configDefaults']['countries'].items():
    money = [*d['tips'], *d['raiseSteps'], *d['driverBonus'].values()]
    assert all(m['currency'] == d['currency'] for m in money), country
print('v0.18.369 ok')
