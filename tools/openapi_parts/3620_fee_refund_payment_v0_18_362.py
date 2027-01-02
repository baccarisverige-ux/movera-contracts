# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.362 (job TEN OF TEN,
# contract.json#stripeFees.refund): the admin's refund of a fee's card payment may name its payment. Additive; the
# description of the call takes its words from contract.json (part 1630).
S["StripeRefundBody"]["properties"]["paymentIntentId"] = s(minLength=1, maxLength=255,
    description="v0.18.362 (contract.json#stripeFees.refund): the payment to give back (StripeFeePayment.paymentIntentId of the row the admin pressed); only that one. Optional: without it the refund runs only when the fee was paid by one card payment.")
assert "v0.18.362" in PATHS["/admin/riders/{riderId}/fees/{tripId}/stripe-refund"]["post"]["description"]
