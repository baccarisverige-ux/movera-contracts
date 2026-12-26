#!/usr/bin/env python3
"""v0.18.325 (SHARED TRIP PAGE, contract.json#shareTrip.ridePage; owner 2026-12-26 "Approved", "No only stopped and
finished"): the page in the look of the app's ride page. Additive; X-Api-Version 0.5."""
import json, re, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 325), c['version']
st = c['shareTrip']; rp = st['ridePage']
S = (spec := yaml.safe_load(open('openapi.yaml', encoding='utf-8')))['components']['schemas']
# Open with the owner: today's rule until he answers.
assert (rp['open']['carBeforePickup'], rp['open']['lastViewMinutes'], rp['open']['stopAddress']) == (False, 0, False)
assert (rp['car']['minMeters'], rp['car']['maxMeters']) == (100, 200) and 'never where it is' in rp['car']['rule']
assert (rp['pins']['decimals'], rp['pins']['cutMeters']) == (3, 150)
# Every older link keeps its shape and its promise.
assert st['public']['fields'] == ['state', 'phase', 'car', 'eta', 'position', 'updatedAt', 'refreshSeconds']
assert 'Missing or anything else = false' in rp['showsRoute'] and S['TripShareCreate'].get('required', []) == []
assert spec['paths']['/rider/trips/{tripId}/share']['post']['requestBody']['required'] is False
FORBIDDEN = re.compile(r'phone|name|fare|price|total|payment|tip$|rating|photo|rider|driver|Id$|zone', re.I)
def names(node, out):
    if isinstance(node, dict):
        if node.get('type') == 'object':
            assert node.get('additionalProperties') is False
            for k, v in node['properties'].items():
                out.add(k); names(v, out)
        for v in node.get('oneOf', []): names(v, out)
    return out
for n, f in (('PublicTripShareRoute', 'liveFields'), ('PublicTripShareStopped', 'stoppedFields')):
    assert list(S[n]['properties']) == rp[f] == S[n]['required'], n
    bad = [x for x in names(S[n], set()) if FORBIDDEN.search(x)]
    assert not bad, (n, bad)
assert 'address' not in S['PublicTripShareRoute']['properties'], 'an address only after an early end'
sw = S['RiderAppConfig']['properties']['shareTrip']['properties']
assert sw['on']['default'] is True and sw['stopAddress']['default'] is False and (sw['lastViewMinutes']['default'], sw['lastViewMinutes']['maximum']) == (0, 60 * st['maxHours'])
m = spec['paths']['/share-map']['get']
assert m['security'] == [] and m['parameters'] == [] and m['servers'][0]['url'].endswith('.invalid')
en = st['texts']['en']
assert all(set(st['texts'][l]) == set(en) and all(st['texts'][l].values()) for l in ('sv', 'fr'))
assert [en[k] for k in ('stepOnTheWay', 'stepAtPickup', 'stepOnTrip', 'stepArriving', 'notExact', 'stoppedTitle')] == ['On the way', 'At pickup', 'On trip', 'Arriving', 'This is not the exact location', 'The ride stopped here'], 'the words of the approved film'
assert (st['texts']['sv']['stepAtPickup'], st['texts']['sv']['subAtPickup']) == ('Vid upphämtning', 'Vid upphämtningen'), 'the step is short, the line under the title is not'
assert 'leaves out texts.notExact' in rp['stopAddress']
notes = open('CONTRACT.md', encoding='utf-8').read() + open('CHANGELOG.md', encoding='utf-8').read()
assert 'v0.18.325 (SHARED TRIP PAGE' in notes
print('v0.18.325 shared trip page, the ride page look, old links keep their promise: ok')
