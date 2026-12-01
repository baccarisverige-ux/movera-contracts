#!/usr/bin/env python3
"""v0.18.186 (owner 2026-11-29 "Everything now"): contract.json#upgradeWhileSearching (ladder defaults, the upgrade waiting
step no longer skipped, transition upgrade_category, UpgradeQuote / UpgradeCommand / TripUpgrade, the two rider paths, the
409 race reasons, pay in the car only, sv/fr/en texts) and contract.json#cancelScreens (fees from the server; the
"Räknas inte" chip only on rider_no_show). Run by scripts/verify.sh (Rule 25)."""
import json, re, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 186), 'version 0.18.186 or later'
u = c['upgradeWhileSearching']
assert u['since'] == '0.18.186'
for k in ('note', 'ladder', 'setting', 'quote', 'confirm', 'races', 'payment', 'projection', 'admin', 'rider', 'driver'):
    assert isinstance(u[k], str) and u[k], k
d = c['configDefaults']['dispatch']['zone']['upgradeOffer']
assert d == {'on': True, 'validitySeconds': 30, 'ladder': {'economy': 'priority', 'comfort': 'premium', 'xl': 'raise', 'child_seat': 'raise', 'premium': 'raise'}}, 'owner ladder (premium = raise, owner 2026-11-29)'
assert 'upgrade' in c['dispatch']['waitingKinds'] and 'upgrade_not_yet' in c['dispatch']['skippedNote'] and 'only its on + afterMin are read' in u['setting']
rows = [r for r in c['transitions'] if r['command'] == 'upgrade_category']
assert rows == [{'command': 'upgrade_category', 'actor': 'rider', 'from': ['searching', 'offered'], 'to': 'searching'}], rows
for r in ('upgrade_not_offered', 'upgrade_not_yet', 'upgrade_not_searching'):
    assert r in u['quote'], r
for r in ('upgrade_quote_expired', 'upgrade_quote_used', 'driver_already_accepted', 'upgrade_quote_not_found', 'version_conflict'):
    assert r in u['races'], r
assert 'searchStartedAt is kept' in u['confirm'] and 'cash' in u['payment']
assert '"next"' in u['ladder'] and '"raise"' in u['ladder'] and '"none"' in u['ladder']
for k, v in u['texts'].items():
    assert set(v) == {'sv', 'fr', 'en'} and all(v.values()), k
    ph = [sorted(re.findall(r'\{(\w+)\}', v[l])) for l in ('sv', 'fr', 'en')]
    assert ph[0] == ph[1] == ph[2], ('placeholders', k)
t = u['texts']
assert t['takingLongTitle']['sv'] == 'Det tar längre tid än vanligt' and t['upgradeSwitch']['sv'] == 'Byt' and t['bookAgain']['sv'] == 'Beställ igen', 'mockup texts'
assert t['offerValid']['sv'] == 'Gäller {time}'
cs = c['cancelScreens']
assert cs['since'] == '0.18.186' and 'Never a number written in an app' in cs['fees'] and 'ONLY on rider_no_show' in cs['driver']
spec = yaml.safe_load(open('openapi.yaml'))
sc, paths = spec['components']['schemas'], spec['paths']
q = paths['/trips/{tripId}/upgrade-quote']['post']
assert q['x-actor'] == ['rider'] and q['responses']['200']['content']['application/json']['schema'] == {'$ref': '#/components/schemas/UpgradeQuote'}
up = paths['/trips/{tripId}/upgrade']['post']
assert up['x-transition'] == 'upgrade_category' and '409' in up['responses']
assert sc['UpgradeCommand']['required'] == ['expectedVersion', 'upgradeQuoteId']
assert sc['UpgradeQuote']['properties']['kind']['enum'] == ['category', 'raise']
assert sc['DispatchDocument']['properties']['upgradeOffer'] == {'$ref': '#/components/schemas/UpgradeOfferSettings'}
assert sc['UpgradeOfferSettings']['properties']['validitySeconds']['default'] == 30
assert sc['TripProjection']['properties']['upgrade'] == {'$ref': '#/components/schemas/TripUpgrade'} and 'upgrade' not in sc['TripProjection'].get('required', [])

md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
assert '\nv0.18.186 (upgrade while searching' in md + ch, 'note'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
print('v0.18.186 ok')
