#!/usr/bin/env python3
"""v0.18.195 (job 0.18.189, biometric sign-in for existing accounts; owner 2026-11-29 "Build now", "SMS only the first time to sign in",
"Yes, build"; renumbered 2026-12-02; owner 2026-12-02 sign-in block, no popup; owner 2026-12-02 the 2 revoke fixes): contract.json#biometricSignIn,
openapi part 2100 (three auth routes, the admin device routes, CountryRules.biometricSignIn), the CONTRACT.md note and the v0.18.191 note
moved word for word to CHANGELOG.md (main's v0.18.194 moved the v0.18.188 note).
Run by scripts/verify.sh from the repository root (own file, Rule 25)."""
import json, re, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 195), 'version 0.18.195 or later'
b = c['biometricSignIn']
assert b['since'] == '0.18.195', 'since'
assert {k: v for k, v in c['configDefaults']['biometricSignIn'].items() if k != 'keepAfterSignOut'} == {'enabled': True, 'maxAgeDays': None, 'askScreen': True, 'invitePush': False, 'askAgainDays': 30, 'autoScan': True}, 'defaults: on, no maximum age (owner: no periodic SMS), ask screen on, push off until shipped'
assert b['maxAgeDaysRange'] == [1, 365] and 'lostAnswerSeconds' not in b and b['apps']['offersMax'] == 2, 'numbers (Fable round 3: lostAnswerSeconds removed)'
assert 'no periodic SMS check' in b['smsAskedWhen'] and 'Nothing biometric ever leaves the phone' in b['note'], 'owner rule + privacy'
assert re.fullmatch(b['deviceIdPattern'], 'a' * 16) and not re.fullmatch(b['deviceIdPattern'], 'a' * 15), 'device id pattern'
for k in ('optInTitle', 'optInBody', 'yes', 'notNow', 'unlockTitle', 'unlockBody', 'useSms', 'failTitle', 'failBody', 'retry', 'changedBody', 'revokedBody', 'settingRow', 'systemReason', 'welcomeBack', 'quickButton', 'otherMethod', 'choiceBack', 'choiceBodyFace', 'choiceBodyFinger', 'choicePrivacyLink', 'choiceUseTitle', 'choiceNoTitle', 'choiceNoLine', 'choiceLater', 'privacyText', 'pushTitle', 'pushBody'):
    t = b['texts'][k]
    assert set(t) == {'sv', 'fr', 'en'} and all(t.values()), 'texts.' + k
    assert all(('{method}' in v) == ('{method}' in t['sv']) for v in t.values()), 'texts.' + k + ' placeholder'
assert b['texts']['choiceUseTitle']['sv'] == 'Använd {method}' and b['texts']['choiceLater']['sv'] == 'Ställ in senare i Inställningar' and 'ONCE' in b['apps']['askSignedIn'], 'owner 2026-12-02: the choice screen'
assert 'askTitle' not in b['texts'], 'the card was replaced by the choice screen'
assert b['texts']['pushBody']['sv'] == 'Aktivera {method} och logga in snabbare utan SMS-kod.' and 'never repeated' in b['invitePush'] and b['quietHours'] == {'from': 21, 'to': 8}, 'one-time push'
assert 'rememberMe' not in b['texts'], 'final design: no Kom ihåg mig'
assert b['texts']['welcomeBack']['sv'] == 'Välkommen tillbaka' and b['texts']['quickButton']['sv'] == 'Logga in med {method}' and b['texts']['otherMethod']['sv'] == 'Annan metod', 'owner 2026-12-02 sign-in block'
assert 'scan starts by itself (autoScan)' in b['apps']['open'] and 'stay on this screen' in b['apps']['quickSignIn'], 'button; the scan by itself only with autoScan'
assert '403 biometric_revoked' in b['adminRevokeHolds'] and 'biometric_revoked' in b['enroll'], 'revoke fix 1'
assert 'session_expired' in b['apps']['endedByMovera'] and 'no scan' in b['apps']['endedByMovera'], 'revoke fix 2'
assert b['texts']['optInTitle']['sv'] == 'Använd {method} nästa gång?' and b['texts']['unlockTitle']['sv'] == 'Lås upp Movera', 'v5 texts'
for k in ('faceId', 'touchId', 'fingerprint', 'faceUnlock', 'biometrics'):
    assert set(b['methodNames'][k]) == {'sv', 'fr', 'en'}, 'methodNames.' + k
# Owner 2026-12-02 "Remove it": the payment sentence is gone (checked at the end).
spec = yaml.safe_load(open('openapi.yaml'))
S, P = spec['components']['schemas'], spec['paths']
assert P['/auth/biometric/refresh']['post']['security'] == [], 'refresh has no bearer'
assert 'security' not in P['/auth/biometric/enroll']['post'] and '201' in P['/auth/biometric/enroll']['post']['responses'], 'enroll bearer, 201'
assert '204' in P['/auth/biometric/revoke']['post']['responses'], 'revoke 204'
assert S['BiometricSignInTokens']['required'] == ['accessToken', 'refreshToken', 'biometricToken'], 'refresh answer'
for w, p in (('Rider', 'riders/{riderId}'), ('Driver', 'drivers/{driverId}')):
    assert P['/admin/' + p + '/biometric-devices']['get']['x-permission'] == b['permissions']['list' + w], w + ' list permission'
    assert P['/admin/' + p + '/biometric-devices/revoke']['post']['x-permission'] == b['permissions']['revoke' + w], w + ' revoke permission'
cr = S['CountryRules']['properties']['biometricSignIn']
assert cr['properties']['enabled']['default'] is True and cr['properties']['maxAgeDays']['default'] is None and cr.get('required', []) == [], 'CountryRules.biometricSignIn optional, defaults'
assert 'v0.18.195' in P['/auth/sign-out']['post']['description'] and 'biometric_revoked' in P['/auth/biometric/enroll']['post']['description'], 'sign-out revokes the device'
md = open('CONTRACT.md', encoding='utf-8').read()
ch = open('CHANGELOG.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version']), 'CONTRACT.md title'
assert '\nv0.18.195 (job 0.18.189, biometric sign-in for existing accounts;' in md + ch, 'note'
assert md.count('\n') <= 1500, 'CONTRACT.md over 1,500 lines'
assert 'v0.18.195 (job 0.18.189, biometric sign-in; Rule 21 / Rule 25: moved from CONTRACT.md word for word' in ch, 'CHANGELOG move line'
assert '\nv0.18.191 (cancel free' in ch and '\nv0.18.191 (' not in md, 'v0.18.191 note in CHANGELOG.md only'
assert 'the v0.18.191 note moved in v0.18.195' in md, 'pointer'
assert P['/admin/biometric-invite/send']['post']['x-permission'] == 'settings.publish' and '200' in P['/auth/biometric/status']['put']['responses'], 'push + status routes'
print('v0.18.195 ok')
# Owner 2026-12-02 answer 3: "Ställ in senare" / Tillbaka asks ONCE more after askAgainDays (admin, default 30, 7-180), then never.
assert c['configDefaults']['biometricSignIn'].get('askAgainDays') == 30 and b.get('askAgainDaysRange') == [7, 180], 'askAgainDays default 30, range 7-180'
assert 'askAgainDays' in b['setting'] and 'askAgain' in b['apps'] and 'Använd inte Face ID' in b['apps']['askAgain'], 'askAgain rule written'
_ad = cr['properties']['askAgainDays']
assert _ad['default'] == 30 and _ad['minimum'] == 7 and _ad['maximum'] == 180, 'CountryRules.biometricSignIn.askAgainDays'
_st = S['BiometricStatus']
assert 'askAgainDays' in _st['properties'] and 'askAgainDays' in _st['required'], 'status answers askAgainDays'
# Owner 2026-12-02 "Yes, automatic": the scan starts by itself when the sign-in screen with the Face ID block is fully shown
# (once per showing; cancel stays), admin setting autoScan (default on), cached by the app from the status answer.
assert c['configDefaults']['biometricSignIn'].get('autoScan') is True, 'autoScan default on'
assert 'autoScan' in b['apps'] and 'foreground' in b['apps']['autoScan'] and 'autoScan' in b['setting'], 'autoScan rule written'
assert 'No scan starts by itself' not in b['apps']['open'], 'the old no-auto-scan line replaced'
assert S['CountryRules']['properties']['biometricSignIn']['properties']['autoScan']['default'] is True, 'CountryRules autoScan'
assert 'autoScan' in S['BiometricStatus']['required'], 'status answers autoScan'
assert 'frosted blur' in b['apps']['scanBlur'] and 'Try again' in b['apps']['scanBlur'], 'owner "Blur it"'
assert b['texts']['signingIn'] == {'sv': 'Loggar in…', 'fr': 'Connexion…', 'en': 'Signing in…'} and b['texts']['signingInCancel']['sv'] == 'Avbryt', 'owner "Loggar in…" + Avbryt'
assert 'signInError' in b['texts'] and 'spinner' in b['apps']['signingIn'] and b['texts']['doneTitle']['sv'] == 'Klart!' and 'choiceDone' in b['apps'], 'wait step + choice success flow'
# Fable review 2026-12-02 (S1-S7) written into the contract.
assert 'never accepted again' in b['lostAnswer'] and b['devicesMax'] == 3 and 'x-movera-device' in b['deviceHeader'], 'S2 / S5 / S1'
assert 'Decision 2026-12-02' in b['enroll'] and 'system biometric scan at enrol time' in b['enroll'] and 'biometric.sign_in' in b['refresh'], 'S5 decision / S6'
assert 'timeout 0' in b['apps']['storage'] and 'CryptoObject' in b['apps']['storage'] and 'no prompt' in b['apps']['storage'], 'A1 / A3'
assert any('expired sessions included' in w for w in b['revokedWhen']) and any('for a rider too' in w for w in b['revokedWhen']), 'S1 + new phone'
assert 'languageOf' in b['invitePush'] and 'zone_out_of_scope' in b['invitePush'] and 'wait for the next send' not in b['invitePush'], 'S3 / S4 / admin text'
assert 'plain white' in b['apps']['choice'], 'white choice screen'
# Fable round 2 (2026-12-02).
assert b['historyDays'] == 90 and 'EVERY session' in b['lostAnswer'], 'B1 + retention'
assert 'RSA key pair' in b['apps']['storage'] and 'one scan per sign-in' in b['apps']['storage'], 'B2'
assert "THIS account's devices" in b['deviceHeader'] and 'biometric.sign_in_refused' in b['refresh'], 'header + S6'
assert b['toConfirm'][0].startswith('Decided') and 'ends the old phone' in b['toConfirm'][0], 'owner rule'
# Fable round 3 texts.
assert 'switchFailed' in b['texts'] and 'scanLocked' in b['texts'] and 'scanUnavailable' in b['texts'] and 'Pricing' in b['admin'], 'round 3 texts'
assert all('payment' not in t for t in b['iosUsage'].values()) and any(t.startswith('Decided (owner 2026-12-02 "Remove it")') for t in b['toConfirm']), 'iOS text: sign-in only'
# Fable round 4 (item 3): the server migration is 0152 (the route job took 0151).
for _f in ('contract.json', 'CONTRACT.md', 'README.md'):
    _t = open(_f).read() + (open('CHANGELOG.md').read() if _f == 'CONTRACT.md' else '')  # v0.18.202: the v0.18.195 note moved to CHANGELOG.md
    assert 'server migration 0151' not in _t and 'server migration 0152' in _t, _f + ': server migration 0152'
assert 'scanFailed' in b['texts'], 'round 4 scanFailed text'
