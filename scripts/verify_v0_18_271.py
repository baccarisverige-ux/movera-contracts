#!/usr/bin/env python3
"""v0.18.271 (row L-PAYOUT-NO-SWITCH, CRITICAL before card ON; ANSWERS-D 12:54, session A 13:03): a per-zone switch
'driver bank payouts', default OFF, at the head of the card job's driver transfers. Off (or missing): no Connect transfer is
planned or sent for that zone's payouts; they stay pending; nothing is marked paid. Technical only, no sentence for a person
(the boss's rule of 13:01). Additive; X-Api-Version 0.5."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 271), c['version']
bp = c['bankPayouts']
assert bp['since'] == '0.18.271' and bp['note'].startswith('v0.18.271') and 'NEXT version' not in bp['note']
assert c['configDefaults']['bankPayouts'] == {'on': False}
for key in ('zoneSwitch', 'off', 'inFlight', 'balance', 'on', 'driverView', 'notTouched', 'press', 'oldServers', 'noWords'):
    assert key in bp and bp[key], key
for w in ('DriverAppConfig.bankPayouts', 'payout\'s zone', 'missing', 'false'):
    assert w in bp['zoneSwitch'], w
for w in ('no Connect transfer', 'pending', 'never marked paid', 'never failed'):
    assert w in bp['off'], w
assert 'may already be at Stripe' in bp['inFlight'] and 'recorded' in bp['inFlight']
assert 'next run' in bp['on'] and 'waited' in bp['on']
assert 'nextPayoutAt' in bp['driverView'] and 'null' in bp['driverView']
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
p = o['components']['schemas']['DriverAppConfig']['properties']['bankPayouts']
assert p['properties']['on']['default'] is False and p.get('additionalProperties') is False
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']) and len(md.split('\n')) <= 1500
notes = md + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.271 (DRIVER BANK PAYOUTS SWITCH' in notes
print('v0.18.271 driver bank payouts switch per zone (default off): ok')
