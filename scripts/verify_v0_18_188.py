#!/usr/bin/env python3
"""v0.18.188 (driver account deletion follow-up ticket + admin deleted accounts history; owner 2026-11-29): contract.json#deletionFollowUp,
openapi part 2030, the CONTRACT.md note and the v0.18.184 note moved word for word to CHANGELOG.md (Rule 21 / Rule 25).
Run by scripts/verify.sh from the repository root (own file, Rule 25)."""
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 188), 'version 0.18.188 or later'
d = c['deletionFollowUp']
assert d['since'] == '0.18.188' and d['category'] == 'account_deletion'
for k in ('note', 'ticket', 'serverOnly', 'followUpOnly', 'adminTicket', 'history', 'privacy', 'csv', 'driver', 'rider', 'admin'):
    assert isinstance(d[k], str) and d[k], k
assert 'account_deletion' not in c['support']['categories'], 'server-only category, never an app topic'
assert 'opens no ticket' in d['ticket'] and 'cannot block or undo' in d['followUpOnly'], 'one ticket, follow-up only'
assert 'Never the phone number' in d['privacy'] and 'after the erase only accountId' in d['privacy'], 'privacy'
spec = yaml.safe_load(open('openapi.yaml'))
P = spec['paths']
assert 'v0.18.188' in P['/driver/account/deletion']['post']['description']
assert P['/admin/deleted-accounts']['get']['operationId'] == 'adminDeletedAccounts'
assert 'text/csv' in P['/admin/deleted-accounts.csv']['get']['responses']['200']['content']
da = spec['components']['schemas']['DeletedAccount']
assert set(da['properties']['kept']['required']) == {'trips', 'earningsEntries', 'walletEntries', 'debts'}
assert 'phone' not in da['properties'], 'no phone'
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'title'
assert d['note'] in md + ch, 'note'
assert md.count('\n') <= 1500, 'CONTRACT.md at most 1500 lines'
assert '\nv0.18.184 (SMS company Infobip first' in ch and '\nv0.18.184 (' not in md, 'v0.18.184 note in CHANGELOG.md only'
assert 'the v0.18.184 note moved in v0.18.188' in md, 'pointer'
print('v0.18.188 deletionFollowUp ok')
# Owner 2026-11-29 "Yes, 30 days alert": the deadline setting, the overdue mark and the alert kind.
assert c['supportDesk']['settings']['defaults']['deletionFollowUpDays'] == 30, 'deadline default 30'
assert c['alertDesk']['kindGroups']['deletion_follow_up'] == 'riders'
assert c['alertDesk']['serverDetection']['kindDefaults']['deletion_follow_up']['level'] == 'important'
assert '30 days alert' in d['deadline'] and 'never blocks or undoes' in d['deadline']
ss = spec['components']['schemas']['SupportSettings']['properties']['deletionFollowUpDays']
assert ss['default'] == 30 and ss['minimum'] == 1 and ss['maximum'] == 365, 'setting 1-365, default 30'
assert 'followUpDueAt' in spec['components']['schemas']['SupportTicket']['properties']
assert 'followUp' in spec['components']['schemas']['SupportTicket']['properties']['late']['properties']
print('v0.18.188 deletion follow-up deadline ok')
# Owner 2026-11-29: reactivation within the erase window (driver only).
r = d['reactivation']
assert 'eraseAfterDays' in r and 'reactivated: true' in r and 'Riders: unchanged' in r and 'migration 0149' in r
assert spec['components']['schemas']['DeletedAccount']['properties']['status']['enum'] == ['closed', 'erased', 'reactivated']
assert 'reactivatedAt' in spec['components']['schemas']['DeletedAccount']['properties']
assert 'reactivated' in spec['components']['schemas']['AuthTokens']['properties']
print('v0.18.188 driver reactivation ok')
