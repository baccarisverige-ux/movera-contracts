#!/usr/bin/env python3
"""v0.18.264 (Q91 answers, leading 19:56): (a) a quote says when its payment method takes no discount; (b) test and example
phone numbers only from the reserved Swedish test range +46701740605..+46701740699."""
import glob, json, re, yaml
c = json.load(open('contract.json', encoding='utf-8'))
assert tuple(int(x) for x in c['version'].split('.')) >= (0, 18, 264), c['version']
o = yaml.safe_load(open('openapi.yaml', encoding='utf-8'))
S = o['components']['schemas']
# (a)
q = S['Quote']['properties']['noDiscountReason']
assert 'noDiscountReason' not in S['Quote'].get('required', []) and q['enum'] == ['discount_not_with_method']
nd = c['promotions']['everyMethod']['quoteNoDiscount']
for w in ('wallet', 'klarna', 'revolut_pay', 'link', 'pay in the car would get', 'absent', 'never with appliedDiscount', 'discount_not_available', 'words are the app'):
    assert w.lower() in nd.lower(), w
# (b) fixtures and examples
def reserved(n):
    return n.startswith('+46701740') and len(n) == 12 and 605 <= int(n[-3:]) <= 699
for f in sorted(glob.glob('fixtures/*.json')):
    for n in re.findall(r'\+467017406\d\d', open(f, encoding='utf-8').read()):
        assert reserved(n), f + ' ' + n
ph = c['adminMasking']['shapes']['phone']
old = c['textsBefore0_18_264']['adminMasking.shapes.phone']
assert ph.startswith(old) and 'e.g. +46•••••••74 for +46701740674' in ph[len(old):]
md = open('CONTRACT.md', encoding='utf-8').read()
assert md.startswith('# Movera shared contract v0.18.') and len(md.split('\n')) <= 1500
print('v0.18.264 quote no-discount reason, reserved test numbers: ok')
# Row 413 (ADMIN-BUSY-LABEL-TEXT), E on rider main 637af836: only on/off is seen; the text is the screen-reader label.
bn = c['busyCategory']['note']
old = c['textsBefore0_18_264']['busyCategory.note']
new = bn[len(old):]
assert bn.startswith(old) and 'row 413' in new
for w in ('turning circle', 'no word', 'busyLabel.on', 'screen-reader label', 'busyLabel.text', 'admin'):
    assert w.lower() in new.lower(), w
print('v0.18.264 busy label sentence: ok')
