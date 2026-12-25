#!/usr/bin/env python3
"""v0.18.313 (2026-12-25): a driver paused after late give-backs gets no booked-ride offer from dispatch. Only text."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 313), c['version']
effect = c['bookLater']['driver']['latePause']['effect']
assert effect.startswith('While it runs: POST /driver/reservations/{tripId}/accept answers 409 conflict, reason reservations_paused')
assert 'are unchanged' not in effect, 'the old sentence on the offers of dispatch is replaced'
for t in ('no offer of a booked ride, exclusive or radar', 'A live ride is offered to him as before', 'may still be taken', 'direct assign to one named driver still goes out'):
    assert t in effect, t
assert c['configDefaults']['reservations']['latePause'] is False, 'off by default'
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
assert effect in o['paths']['/driver/reservations/{tripId}/accept']['post']['description'], 'openapi says the same'
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.313 (A PAUSED DRIVER GETS NO BOOKED-RIDE OFFER' in notes and notes.count('v0.18.288 (DRIVING LIMIT: ON') == 1
print('v0.18.313 a paused driver gets no booked-ride offer: ok')
