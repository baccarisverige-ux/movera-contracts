#!/usr/bin/env python3
"""NEXT_SOS_SMS (working name, SAFETY, S1 (b), L-SOS-SMS-LATE): the driver SOS SMS carries the newest of the driver's
own places (the press's GPS, the car's place when the SMS is written), the case's place only when neither has one, and
its age is counted to when the SMS is written. Words only, nothing new on the wire, no new words. X-Api-Version 0.5.
At the join the release session renames this file to scripts/verify_v<major>_<minor>_<patch>.py with the number it gives
(and adds it to the list in scripts/verify.sh); until then run it by hand: python3 scripts/next_sos_sms_newest.py"""
import json
import yaml
c = json.load(open('contract.json', encoding='utf-8'))
r = c['sosSmsNewestPlace']
assert r['since'] == 'NEXT_SOS_SMS'
for t in ('NEWEST', 'WHEN THE SMS IS WRITTEN', 'counts as the server\'s clock', 'keep the old order',
          'never the rider\'s phone GPS first', 'not to the time of the press', 'exactly as before',
          'stay word for word (Rule 21)', 'X-Api-Version stays 0.5', 'nothing new on the wire', 'no new words',
          'never fails the SOS'):
    assert t in r['rule'], t
s = c['sosContactsSms']
pa = s['placeAge']
assert 'NEXT_SOS_SMS' in pa['newest'] and 'sosSmsNewestPlace' in pa['newest'] and 'stay word for word' in pa['newest']
# Rule 21: the older lines are kept word for word.
assert "else the case's position; never the rider's phone GPS first" in s['text']
assert 'before the time of this driver press' in pa['rule']
assert pa['press'].startswith('v0.18.334 (sosPlaceTime;')
assert pa['afterSeconds'] == 120
# No new words: the texts are the decided ones, in sv, fr, en.
assert set(s['texts']['lastKnown']) == {'sv', 'fr', 'en'}
assert set(s['texts']) == {'sms', 'noPosition', 'lastKnown', 'admin', 'driver', 'driverContactsOn', 'driverContactsOff'}, set(s['texts'])
spec = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
ip = spec['components']['schemas']['IncidentPosition']
assert ip['required'] == ['lat', 'lng', 'at'] and set(ip['properties']) == {'lat', 'lng', 'accuracyM', 'at'}, 'nothing new on the wire'
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'NEXT_SOS_SMS (`sosSmsNewestPlace`, working name)' in md and len(md.split('\n')) <= 1500
print('NEXT_SOS_SMS the driver SOS SMS carries the newest place, aged to the SMS: ok')
