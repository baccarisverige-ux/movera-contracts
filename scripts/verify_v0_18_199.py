#!/usr/bin/env python3
"""v0.18.199 (owner 2026-12-03 "Keep Face ID after logout"): a plain sign-out keeps the phone's Face ID while
CountryRules.biometricSignIn.keepAfterSignOut is on (default true; false = the v0.18.195 rule); the sign-in screen
shows the same v3 block as on open. Every other revoke is unchanged. Openapi part 2130.
Run by scripts/verify.sh from the repository root (own file, Rule 25)."""
import json, yaml
c = json.load(open('contract.json'))
assert tuple(map(int, c['version'].split('.'))) >= (0, 18, 199), 'version 0.18.199 or later'
b = c['biometricSignIn']
assert c['configDefaults']['biometricSignIn'].get('keepAfterSignOut') is True, 'keepAfterSignOut default true'
k = b['keepAfterSignOut']
assert 'Keep Face ID after logout' in k and 'false' in k, 'keepAfterSignOut rule'
rw = b['revokedWhen']
assert not any(w == 'the person signs out (POST /auth/sign-out revokes the device whose last session it is)' for w in rw), 'plain sign-out no longer always revokes'
assert any('signs out' in w and 'keepAfterSignOut' in w and 'false' in w for w in rw), 'sign-out revokes only with the setting off'
for must in ('turns "Logga in med Face ID" off', 'an admin revokes', 'an SMS sign-in on another phone', 'a phone or e-mail change', 'a reused biometric token', 'account is closed', 'Movera revoked it'):
    assert any(must in w for w in rw), 'still revokes: ' + must
assert 'own sign-out' in b['refresh'] and 'keepAfterSignOut' in b['refresh'], 'refresh exempts only the own sign-out with the setting on'
assert 'keepAfterSignOut' in b['setting'] and 'keepAfterSignOut' in b['admin'] and 'Keep Face ID after logging out' in b['admin'], 'admin switch'
assert 'keepAfterSignOut' in b['smsAskedWhen'], 'SMS after sign-out only with the setting off'
assert 'signedOut' in b['apps'] and 'mockup-faceid-v3.png' in b['apps']['signedOut'] and 'Annan metod' in b['apps']['signedOut'], 'apps.signedOut: the same v3 block'
assert 'keepAfterSignOut' in b['status'], 'status answers keepAfterSignOut'
spec = yaml.safe_load(open('openapi.yaml'))
cr = spec['components']['schemas']['CountryRules']['properties']['biometricSignIn']['properties']
assert cr['keepAfterSignOut']['type'] == 'boolean' and cr['keepAfterSignOut']['default'] is True, 'CountryRules.biometricSignIn.keepAfterSignOut'
st = spec['components']['schemas']['BiometricStatus']['properties']
assert st['keepAfterSignOut']['type'] == 'boolean', 'BiometricStatus.keepAfterSignOut'
assert 'keepAfterSignOut' in spec['paths']['/auth/sign-out']['post']['description'], 'sign-out description'
assert open('CONTRACT.md').read().startswith('# Movera shared contract v' + c['version']), 'CONTRACT.md title'
print('v0.18.199 ok')
# Owner 2026-12-03 "Wait for a tap": right after the own Logga ut no scan by itself; a cold start keeps autoScan.
_so = b['apps']['signedOut']
assert 'Wait for a tap' in _so and 'cold start' in _so, 'apps.signedOut: wait for a tap after Logga ut'
# Fable round 1: the own sign-out is never read as "ended by Movera" (P1 publish revoke, race).
assert 'keep_after_sign_out_off' in b['keepAfterSignOut'], 'on -> off ends the kept phones'
assert 'session_ended' in _so, 'own sign-out never read as ended by Movera'
print('v0.18.199 round 1 ok')
