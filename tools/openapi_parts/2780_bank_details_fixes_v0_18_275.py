# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.275 (L on 0.18.274): four fixes before
# any zone goes typed (contract.json#driverBankDetails.fixes275).
_F275 = C["driverBankDetails"]["fixes275"]
_V275 = "v0.18.275 (contract.json#driverBankDetails.fixes275): "
_R = S["BankDetailsReveal"]
for _k in ("holdUntil", "manualHold", "nameDiffers"):
    assert _k not in _R["properties"], _k
_R["properties"]["changedAt"] = ref("Timestamp") if "changedAt" not in _R["properties"] else _R["properties"]["changedAt"]
_R["properties"]["holdUntil"] = ref("Timestamp")
_R["properties"]["manualHold"] = b("The admin's manual payout hold is set.")
_R["properties"]["nameDiffers"] = b("The holder's name differs from the driver's verified name.")
_R["required"] = list(_R["required"]) + ["nameDiffers"]
_R["description"] = _R["description"] + " " + _V275 + _F275["revealShowsHold"]
_RV = PATHS["/admin/drivers/{driverId}/bank-details/reveal"]["post"]
_RV["description"] = _RV["description"] + " " + _V275 + _F275["revealShowsHold"]
_PU = PATHS["/driver/bank-details"]["put"]
_PU["description"] = _PU["description"] + " " + _V275 + _F275["keyedHash"] + " " + _F275["recentChangeAlert"]
_DM = S["DriverAppConfig"]["properties"]["bankDetails"]
_DM["description"] = _DM["description"] + " " + _V275 + _F275["oneWayOnly"]
