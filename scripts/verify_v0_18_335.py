#!/usr/bin/env python3
"""v0.18.335: what a wide position may do (sendAge.widePlace, sendAge.noWidth). It never replaces the car's place; a driver
with only rough places keeps getting offers; accuracy 0 from an app without the age at sending counts as before. Words
only; the replaced wording is kept. X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 335), c['version']
s = c['sendAge']
for t in ('never replaces the car\'s place', 'the last good place stays', 'automatic arrival, the trip\'s events and the driven distance take nothing from it',
          'heard in the last 300 s', 'a driver with only rough places keeps getting offers', 'An old place that is sent again keeps its first time'):
    assert t in s['widePlace'], t
for t in ('accuracy stays required', 'This holds for a position that carries ageAtSendMs', 'counts as it did before this rule: not wide'):
    assert t in s['noWidth'], t
# Rule 21: the replaced wording is kept.
assert s['widePlaceBefore0_18_335'].startswith('Replaced (kept, Rule 21)') and 'automatic dispatch, automatic arrival' in s['widePlaceBefore0_18_335']
assert s['noWidthBefore'].startswith('Replaced (kept, Rule 21)')
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert o['info']['version'] == c['version']
print('v0.18.335 what a wide position may do: ok')
