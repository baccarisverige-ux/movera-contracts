# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.229 (owner 2026-12-18, Fable
# 10.H-2 corrected): the wallet agreement is turned off, contract.json#cardPayments.walletAgreement.required = false.
# Additive, descriptions only: the route, schemas and refusals of v0.18.226 (part 2340) stay as they are.
_WA229 = C["cardPayments"]["walletAgreement"]
assert _WA229["required"] is False
_VWA229 = " v0.18.229 (contract.json#cardPayments.walletAgreement.requiredNote): "
PATHS["/rider/wallet-agreement"]["get"]["description"] += _VWA229 + _WA229["requiredNote"]
S["WalletAgreementAccept"]["description"] += _VWA229 + "optional while required is false; never refused when missing."
for _s229w in ("CreateTripRequest", "UpdateTripRequest"):
    S[_s229w]["properties"]["walletAgreement"]["description"] += _VWA229 + "optional while required is false; never refused when missing."
