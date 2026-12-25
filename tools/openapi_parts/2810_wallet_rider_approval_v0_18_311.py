# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.311: the rider approves her own
# dearer change on an Apple Pay or Google Pay ride in the wallet's sheet (contract.json#cardPayments.walletRiderApproval).
_WRA = C["cardPayments"]["walletRiderApproval"]
_V311 = "v0.18.311 (contract.json#cardPayments.walletRiderApproval): "
for _n in ("UpdateTripRequest", "RaisePriceCommand", "RescheduleCommand"):
    assert "walletPaymentMethodId" not in S[_n]["properties"], _n
    S[_n]["properties"]["walletPaymentMethodId"] = s(_V311 + _WRA["field"] + " " + _WRA["rule"], pattern="^pm_[A-Za-z0-9_]{1,250}$")
for _m, _p in (("patch", "/trips/{tripId}"), ("post", "/trips/{tripId}/raise-price"), ("post", "/trips/{tripId}/reschedule")):
    _o = PATHS[_p][_m]
    _o["description"] = _o.get("description", "") + " " + _V311 + _WRA["rule"] + " " + _WRA["check"]
