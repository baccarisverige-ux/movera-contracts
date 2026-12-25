#!/usr/bin/env python3
"""v0.18.293 (second check of server #507 and admin #535): a refund given back by hand has its own state, given_back. It is
never told as "sent to the card". Additive; X-Api-Version 0.5; the rider's words were approved by the owner on 2026-12-25."""
import json, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 293), c['version']
P = c['cardPayments']
row = P['refundDestinationCardRow']
for text in (row['cardRefund'], P['cardRefundFailedAdmin']['givenBack']):
    assert 'v0.18.293' in text and 'given_back' in text and 'givenBackAt' in text, text[-300:]
gb = row['givenBack']
for t in ('never', 'card', 'given_back', '14 days', 'older app'):
    assert t in gb['rule'], t
for part in ('title', 'help'):
    assert set(gb[part]) == {'en', 'sv', 'fr'}, part
    for lang, words in gb[part].items():
        low = words.lower()
        # The money may have gone by Swish, bank, cash or Stripe's dashboard: the words name no place.
        assert not any(w in low for w in ('card', 'kort', 'carte', 'swish', 'bank', 'banque')), (part, lang)
        assert ('{amount}' in words) == (part == 'title'), (part, lang)
assert 'Approved by the owner on 2026-12-25' in gb['wordsStatus']
assert gb['title']['en'] == '{amount} paid back to you.' and gb['help']['en'] == "Can't find the money? Contact support."
assert gb['title']['sv'] == '{amount} har betalats tillbaka till dig.' and gb['help']['sv'] == 'Hittar du inte pengarna? Kontakta support.'
assert gb['title']['fr'] == '{amount} vous ont été remboursés.' and gb['help']['fr'] == "Vous ne trouvez pas l'argent\u00a0? Contactez le support."
fee = P['cardRefundFailedAdmin']['feeRows']
assert 'fee_refund:' in fee and '404' in fee and 'It is given back' in fee
s = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))['components']['schemas']['RiderCardRefund']
assert s['properties']['state']['enum'] == ['on_its_way', 'sent', 'failed', 'not_charged', 'given_back']
assert 'givenBackAt' in s['properties'] and s['required'] == ['state']
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v' + c['version'])
assert 'v0.18.293 (GIVEN BACK IS NOT SENT' in md + open('CHANGELOG.md', encoding='utf-8').read()
print('v0.18.293 a refund given back by hand is never told as sent to the card: ok')
