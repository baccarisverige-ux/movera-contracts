#!/usr/bin/env python3
"""v0.18.195 (job 0.18.189, biometric sign-in for existing accounts; owner 2026-11-29 "Build now", "SMS only the first time to sign in",
"Yes, build"; renumbered 2026-12-02; owner 2026-11-30 short question; owner 2026-12-02 the 2 revoke fixes): contract.json#biometricSignIn,
openapi part 2100 (three auth routes, the admin device routes, CountryRules.biometricSignIn), the CONTRACT.md note and the v0.18.188 note
moved word for word to CHANGELOG.md.
Run by scripts/verify.sh from the repository root (own file, Rule 25)."""
import json, re, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 195), 'version 0.18.195 or later'
b = c['biometricSignIn']
assert b['since'] == '0.18.195', 'since'
assert c['configDefaults']['biometricSignIn'] == {'enabled': True, 'maxAgeDays': None}, 'defaults: on, no maximum age (owner: no periodic SMS)'
assert b['maxAgeDaysRange'] == [1, 365] and b['lostAnswerSeconds'] == 60 and b['apps']['offersMax'] == 2, 'numbers'
assert 'no periodic SMS check' in b['smsAskedWhen'] and 'Nothing biometric ever leaves the phone' in b['note'], 'owner rule + privacy'
assert re.fullmatch(b['deviceIdPattern'], 'a' * 16) and not re.fullmatch(b['deviceIdPattern'], 'a' * 15), 'device id pattern'
for k in ('optInTitle', 'optInBody', 'yes', 'notNow', 'unlockTitle', 'unlockBody', 'useSms', 'failTitle', 'failBody', 'retry', 'changedBody', 'revokedBody', 'settingRow', 'systemReason', 'askTitle'):
    t = b['texts'][k]
    assert set(t) == {'sv', 'fr', 'en'} and all(t.values()), 'texts.' + k
    assert all(('{method}' in v) == ('{method}' in t['sv']) for v in t.values()), 'texts.' + k + ' placeholder'
assert b['texts']['askTitle'] == {'sv': 'Använd {method}?', 'fr': 'Utiliser {method} ?', 'en': 'Use {method}?'}, 'owner 2026-11-30 short question'
assert 'NO body text' in b['apps']['askSignedIn'] and 'offersMax' in b['apps']['askSignedIn'], 'short question: no body, counts in the 2 offers'
assert '403 biometric_revoked' in b['adminRevokeHolds'] and 'biometric_revoked' in b['enroll'], 'revoke fix 1'
assert 'session_expired' in b['apps']['endedByMovera'] and 'no scan' in b['apps']['endedByMovera'], 'revoke fix 2'
assert b['texts']['optInTitle']['sv'] == 'Använd {method} nästa gång?' and b['texts']['unlockTitle']['sv'] == 'Lås upp Movera', 'v5 texts'
for k in ('faceId', 'touchId', 'fingerprint', 'faceUnlock', 'biometrics'):
    assert set(b['methodNames'][k]) == {'sv', 'fr', 'en'}, 'methodNames.' + k
assert all('Face ID can also be used to confirm a payment.' in v for v in b['iosUsage'].values()), 'iOS text keeps the payment sentence'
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
assert '\nv0.18.188 (driver account deletion' in ch and '\nv0.18.188 (' not in md, 'v0.18.188 note in CHANGELOG.md only'
assert 'the v0.18.188 note moved in v0.18.195' in md, 'pointer'
print('v0.18.195 ok')
