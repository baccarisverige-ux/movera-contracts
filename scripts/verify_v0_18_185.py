#!/usr/bin/env python3
"""v0.18.185 (Dela resestatus switches fix; owner 2026-11-29 "Only fix the bug now"): contract.json#tripSharePrefs,
openapi Rider.safety / RiderSafetyUpdate tripShare + tripShareAuto (part 2010), the CONTRACT.md note and the v0.18.181
note moved word for word to CHANGELOG.md (Rule 21 / Rule 25). Run by scripts/verify.sh (own file, Rule 25)."""
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 185), 'version 0.18.185 or later'
p = c['tripSharePrefs']
assert p['since'] == '0.18.185', 'since'
for k in ('note', 'fields', 'update', 'contacts', 'migration', 'rider', 'driver', 'admin', 'oldApps'):
    assert isinstance(p[k], str) and p[k], k
assert '0146' in p['migration'], 'migration 0146'
sc = yaml.safe_load(open('openapi.yaml'))['components']['schemas']
rs, ru = sc['RiderSafety'], sc['RiderSafetyUpdate']
assert rs['required'] == ['pinAlways', 'tripShare', 'tripShareAuto'], 'RiderSafety required'
assert rs['properties']['tripShare']['type'] == 'boolean' and rs['properties']['tripShareAuto']['type'] == 'boolean', 'fields'
assert 'required' not in ru and ru['minProperties'] == 1 and ru['additionalProperties'] is False, 'update: any of the three'
assert set(ru['properties']) == {'pinAlways', 'tripShare', 'tripShareAuto'}, 'update fields'
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
assert '\nv0.18.185 (Dela resestatus switches fix' in md + ch, 'note'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
assert '\nv0.18.181 (job 0.18.177' in ch and '\nv0.18.181 (' not in md, 'v0.18.181 note in CHANGELOG.md only'
print('v0.18.185 ok')
