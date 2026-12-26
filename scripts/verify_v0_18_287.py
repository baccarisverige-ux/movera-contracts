#!/usr/bin/env python3
"""v0.18.287 (YEAR FILE PAYEE, EU DAC7, 2026-12-25): the payee of the year file is the company of the ride, not of today; the
optional mark DriverIncomeRow.unstampedCheck and the last CSV column. Only added text and one optional field."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 287), c['version']
d = c['driverIncomeYear']
old, new = d['payee'].split(' v0.18.287 ', 1)
assert old.endswith('so bank is null until a later job stores them as data.'), 'the old text stays, text added'
for t in ('the payee is read per ride, not per year', 'the company the driver drove for at that moment', 'never guessed', 'which means check by hand', 'Open for the accountant: whether the tax office wants', 'unstampedCheck { entries, payouts, driverIds }', "stays under the payee of today"):
    assert t in new, t
assert 'v0.18.287: one more column, the last: unstampedCheck' in d['admin']['csv'], 'csv column'
assert 'v0.18.287: one row per payee he had in the year' in d['driver']['fleetDriver'], 'the driver sees both rows'
assert 'v0.18.287: one row per payee he had in the year and currency (fleetDriver), not one row per currency.' in d['driver']['endpoint'], 'the endpoint sentence says one row per payee (A3-2, Rule 0 gap of row 16)'
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
row = o['components']['schemas']['DriverIncomeRow']['allOf'][1]
f = row['properties']['unstampedCheck']
assert f['required'] == ['entries', 'payouts', 'driverIds'] and 'unstampedCheck' not in row['required'], 'optional'
assert 'v0.18.287: one row per payee' in o['paths']['/driver/income-statement']['get']['description']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.287 (YEAR FILE PAYEE' in notes and notes.count('v0.18.285 (RIDE CHECK: THE REASON') == 1
print('v0.18.287 year file payee: ok')
