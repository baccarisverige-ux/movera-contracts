# v0.18.226 part (payment builder P1, step 6: owner Q2): the wallet agreement (contract.json#cardPayments.walletAgreement).
# Run by scripts/verify_v0_18_226.py from the repository root; fails on any missing key.
import json, os, yaml
assert os.path.isfile('contract.json') and os.path.isfile('openapi.yaml'), 'run from the contracts repository root'
c = json.load(open('contract.json'))
spec = yaml.safe_load(open('openapi.yaml'))
S = spec['components']['schemas']
W = c['cardPayments']['walletAgreement']
assert W['since'] == '0.18.226' and W['version'] == 1 and 'wording pending owner OK' in W['note'] and 'answers.md:69' in W['note']
for lang in ('en', 'sv', 'fr'):
    assert '{wallet}' in W['texts'][lang], lang
    for r in ('wallet_agreement_required', 'wallet_agreement_outdated'):
        assert W['errorTexts'][r][lang], (r, lang)
assert W['walletNames'] == {'apple_pay': 'Apple Pay', 'google_pay': 'Google Pay'}
assert '400 invalid_request reason wallet_agreement_required' in W['rule'] and '409 conflict reason wallet_agreement_outdated' in W['rule'] and 'last_accepted_at' in W['rule']
assert 'ANY version' in W['offSession'] and 'language removed' in W['erasure'] and 'DPAN' in W['appleMerchantToken']
assert 'get' in spec['paths']['/rider/wallet-agreement'] and 'never keeps the answer across app starts' in W['served']  # owner 2026-12-17 replaced the caching sentence
assert 'No app-version exception' in W['rule'] and 'same timing' in W['erasure']
for name in ('CreateTripRequest', 'UpdateTripRequest'):
    assert 'walletAgreement' in S[name]['properties'], name
assert set(S['WalletAgreementAccept']['required']) == {'version', 'accepted'}
print('v0.18.226 part wallet_agreement ok')
# Owner 2026-12-17 (via Fable): the sheet shows the first time and after a version change only; GET answers accepted.
_W = json.load(open('contract.json'))['cardPayments']['walletAgreement']
assert 'not on every booking' in _W['rule'] and 'agreement sheet the first time' in _W['rule']
assert 'accepted true = no sheet' in _W['served'] and 'never keeps the answer across app starts' in _W['served'] and 'within that one booking flow' not in _W['served']
assert _W['sheet']['title'] == {'en': 'Payment agreement', 'sv': 'Betalningsavtal', 'fr': 'Accord de paiement'}
assert _W['sheet']['button'] == {'en': 'Agree and continue', 'sv': 'Godkänn och fortsätt', 'fr': 'Accepter et continuer'}
assert 'wording pending owner OK' in _W['sheet']['note']
import yaml as _y
_S = _y.safe_load(open('openapi.yaml'))['components']['schemas']
assert 'accepted' in _S['WalletAgreementText']['required'] and _S['WalletAgreementText']['properties']['accepted']['type'] == 'boolean'
assert 'not on every booking' in _S['WalletAgreementAccept']['properties']['accepted']['description']
print('v0.18.226 part wallet_agreement sheet ok')
