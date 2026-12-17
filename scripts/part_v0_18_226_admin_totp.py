# v0.18.226 part (payment builder P1, step 3: fix plan 13a, owner Q6): admin two-step sign-in
# (contract.json#adminTwoFactor). Run by scripts/verify_v0_18_226.py from the repository root; fails on any missing key.
import json, os, yaml
assert os.path.isfile('contract.json') and os.path.isfile('openapi.yaml'), 'run from the contracts repository root'
c = json.load(open('contract.json'))
spec = yaml.safe_load(open('openapi.yaml'))
S, Pa = spec['components']['schemas'], spec['paths']
T = c['adminTwoFactor']
assert T['since'] == '0.18.226'
for k in ('note', 'code', 'sessions', 'freshCode', 'switch', 'signIn', 'replay', 'lockout', 'enrolToken', 'enrol', 'recovery', 'newAdmin', 'reset', 'notices', 'storage', 'testRobot', 'adminScreens'):
    assert isinstance(T[k], str) and T[k], k
assert 'ships OFF' in T['switch'] and 'fresh code' in T['switch'] and 'reason' in T['switch']
assert 'ADMIN_TOTP_KEY' in T['storage'] and 'STARTS without it' in T['storage'] and 'never in a repository' in T['storage'] and 'key_id' in T['storage'] and 'totp-reset' in T['storage'] and 'recovery codes still work' in T['storage']
assert 'end when the switch goes ON' in T['sessions'] and '900' in T['sessions'] and 'password_required' in T['enrol'] and 'totp_required' in T['newAdmin']
assert '10-minute' in T['enrolToken'] and 'never writes it to its log' in T['enrolToken']
assert 'refuses to start with it in production' in T['testRobot']
assert 'never works twice' in T['replay'] and 'sign_in_locked' in T['freshCode'] and 'counts as a failure' in T['freshCode']
for r in T['errors']:
    for lang in ('en', 'sv', 'fr'):
        assert T['errorTexts'][r][lang], (r, lang)
assert {'totpCode', 'recoveryCode'} <= set(S['AdminSignInRequest']['properties']) and S['AdminSignInRequest']['required'] == ['email', 'password']
for p, m in (('/admin/auth/totp/enrol', 'post'), ('/admin/auth/totp/enrol/confirm', 'post'), ('/admin/auth/totp', 'get'), ('/admin/security/two-factor', 'get'), ('/admin/security/two-factor', 'put'), ('/admin/agents/{adminId}/totp/reset', 'post')):
    assert m in Pa[p], (p, m)
assert S['AdminTwoFactorSettingCommand']['required'] == ['required'] and 'recoveryCode' in S['AdminTwoFactorSettingCommand']['properties'] and 'password' in S['AdminTotpEnrolStartCommand']['properties']
assert 'reserved in auth.admin' in T['note'] and c['auth']['admin']['secondFactor'].startswith('none in v0.5.1'), 'auth.admin.secondFactor kept as it was'
print('v0.18.226 part admin_totp ok')
# v0.18.226 P1 step 8 (a) (Fable A1-A7): card ON needs "Require two-step sign-in for every admin" ON, and the switch cannot go OFF while card is ON.
_G = json.load(open('contract.json'))['cardPayments']['cardNeedsTwoFactor']
assert _G['since'] == '0.18.226' and 'publish' in _G['publish'] and 'restore' in _G['publish'] and 'draft' in _G['publish']
assert 'FOR SHARE' in _G['race'] and 'standards' in _G['switchOff']
_E = _G['errorTexts']
assert set(_E) == {'card_needs_two_factor', 'two_factor_needed_for_card'}
assert 'Require two-step sign-in for every admin' in _E['card_needs_two_factor']['en']
assert 'Kräv tvåstegsinloggning för alla administratörer' in _E['card_needs_two_factor']['sv']
assert 'Exiger la connexion en deux étapes pour tous les administrateurs' in _E['card_needs_two_factor']['fr']
assert all(set(v) == {'en', 'sv', 'fr'} for v in _E.values())
assert '400' in _G['publish'] and '409' in _G['switchOff']
print('v0.18.226 part admin_totp card guard ok')
# v0.18.226 P1 step 8 (c): the card-on list is a server document.
_L = json.load(open('contract.json'))['cardPayments']['cardOnList']
assert 'docs/CARD-ON-LIST.md' in _L and 'movera-server' in _L
print('v0.18.226 part card-on list pointer ok')
_P = yaml.safe_load(open('openapi.yaml'))['paths']
assert 'card_needs_two_factor' in _P['/admin/config/{doc}/publish']['post']['description'] and 'card_needs_two_factor' in _P['/admin/config/{doc}/restore']['post']['description']
assert 'two_factor_needed_for_card' in _P['/admin/security/two-factor']['put']['description']
print('v0.18.226 part card guard openapi ok')
