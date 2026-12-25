# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.314: an Apple Pay / Google Pay
# payment is never charged automatically (contract.json#cardPayments.walletNeverAutomatic). Words only, nothing on the wire.
_WNA = C["cardPayments"]["walletNeverAutomatic"]
_V314 = "v0.18.314 (contract.json#cardPayments.walletNeverAutomatic): "
_o = PATHS["/rider/card-debts/{tripId}/pay"]["post"]
_o["description"] = _o.get("description", "") + " " + _V314 + _WNA["debt"]
