# v0.18.226 part (payment builder P1, Fable fix plan step 7: webhooks out of the write limit, secret rotation):
# contract.json#cardPayments.webhooks. Run by scripts/verify_v0_18_226.py from the repository root; fails on any missing key.
import json, os
assert os.path.isfile('contract.json'), 'run from the contracts repository root'
c = json.load(open('contract.json'))
W = c['cardPayments']['webhooks']
assert W['since'] == '0.18.226'
for k in ('note', 'endpoints', 'writeLimit', 'secrets', 'rotation', 'events', 'eventsChecked', 'ignored', 'owner'):
    assert W[k], k
E = W['endpoints']
assert 'POST /webhooks/stripe' in E['platform'] and 'STRIPE_WEBHOOK_SECRET' in E['platform']
assert 'POST /webhooks/stripe-connect' in E['connect'] and 'STRIPE_CONNECT_WEBHOOK_SECRET' in E['connect']
assert 'at most two' in W['secrets'] and 'bad_webhook_secret' in W['secrets'] and 'whsec_' in W['secrets']
assert 'never' in W['rotation'] and 'new,old' in W['rotation']
P, C = W['events']['platform'], W['events']['connect']
for e in ('payment_intent.succeeded', 'payment_intent.payment_failed', 'payment_intent.processing', 'payment_intent.canceled', 'charge.refunded',
          'charge.refund.updated', 'refund.failed', 'charge.dispute.created', 'charge.dispute.updated', 'charge.dispute.closed', 'setup_intent.setup_failed', 'transfer.reversed'):
    assert e in P, e
for e in ('account.updated', 'account.external_account.created', 'account.external_account.updated', 'account.external_account.deleted', 'payout.failed'):
    assert e in C, e
assert 'transfer.failed' not in P and 'transfer.failed' in W['ignored']
assert 'checked by the owner in the dashboard' in W['eventsChecked']
print('v0.18.226 part webhooks ok')
