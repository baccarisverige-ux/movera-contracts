#!/usr/bin/env python3
"""v0.18.357 (job TEN OF TEN, owner 2027-01-01): an automatic offer that is open when a pair is blocked is taken back. Words only; X-Api-Version 0.5."""
import json
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 357), c['version']
words = c['blockedPairs']['dispatch']
for w in ('v0.18.357', 'an offer that is already open when the pair is made', 'that an automatic way sent (Offer.source system) are taken back', 'the accept reads the pair again and answers 409 conflict, reason offer_withdrawn', "neither closed nor refused (owner 2026-11-06 'Leave as now')", 'a booked ride he already holds stays his (owner 2026-12-29)'):
    assert w in words, w
assert 'withdrawn' in c['offerStatus']
md = open('CONTRACT.md', encoding='utf-8').read()
assert 'v0.18.357 (' in md and 'contract.json#blockedPairs.dispatch' in md
print('v0.18.357 ok')
