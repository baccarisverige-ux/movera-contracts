#!/usr/bin/env python3
"""Before0_18_NEXT (working name, SAFETY, A2 SOS place): IncidentPosition.at is when the phone measured the place, never
when it was sent or pressed; no measured time = no position; an unknown width is left out; the driver SOS SMS judges the
press's own GPS by its at. Words only, nothing new on the wire. X-Api-Version 0.5.
At the join the release session renames this file to scripts/verify_v<major>_<minor>_<patch>.py with the number it gives
(and adds it to the list in scripts/verify.sh); until then run it by hand: python3 scripts/next_sos_place_time.py"""
import json
import yaml
c = json.load(open('contract.json', encoding='utf-8'))
p = c['sosPlaceTime']
assert p['since'] == 'Before0_18_NEXT'
for t in ('MEASURED', 'never the time it was sent or pressed', 'sends no position', 'never stamps an old place',
          'left out, never sent as 0', 'never sets its at', 'X-Api-Version stays 0.5', 'nothing new on the wire'):
    assert t in p['rule'], t
pa = c['sosContactsSms']['placeAge']
assert 'Before0_18_NEXT' in pa['press'] and 'its at' in pa['press'] and 'stays word for word' in pa['press']
# Rule 21: the v0.18.304 rule is kept word for word; no new words.
assert "The press's own GPS" in pa['rule'] and 'exactly as before' in pa['rule']
assert set(c['sosContactsSms']['texts']['lastKnown']) == {'sv', 'fr', 'en'}
assert 'DECIDED by the owner' in pa['wordsDecided'] and '26 Dec 2026' in pa['wordsDecided']
spec = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
ip = spec['components']['schemas']['IncidentPosition']
assert ip['required'] == ['lat', 'lng', 'at'] and set(ip['properties']) == {'lat', 'lng', 'accuracyM', 'at'}, 'nothing new on the wire'
assert 'never when it was sent or pressed' in ip['description']
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'Before0_18_NEXT (`sosPlaceTime`, working name)' in md and len(md.split('\n')) <= 1500
print('Before0_18_NEXT an SOS place goes with the time it was measured: ok')
