# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.300: bankPayouts is a kept key, the code
# is asked once at the publish, and the payout day is left out while the switch holds a bank payout (contract.json#bankPayouts).
_BP3 = {_k: _t.removeprefix("v0.18.300: ") for _k, _t in C["bankPayouts"].items()}
_V300 = "v0.18.300 (contract.json#bankPayouts): "
for _m, _p, _ks in (("put", "", ("changes272", "kept", "draftSave")), ("post", "/publish", ("changes272", "changeAtPublish", "pendingDraft", "kept")), ("post", "/restore", ("kept",)), ("post", "/use-standard", ("kept",))):
    _o = PATHS["/admin/config/{doc}" + _p][_m]
    _o["description"] = _o["description"] + " " + _V300 + " ".join(_BP3[_k] for _k in _ks)
_B3 = S["DriverAppConfig"]["properties"]["bankPayouts"]
_B3["description"] = _B3["description"] + " " + _V300 + _BP3["kept"] + " " + _BP3["copiedDocuments"]
for _p in ("/driver/payouts", "/driver/payouts/week"):
    PATHS[_p]["get"]["description"] = (PATHS[_p]["get"].get("description", "") + " " + _V300 + _BP3["payoutDay"]).lstrip()
_BH = PATHS["/admin/payouts/{payoutId}/paid"]["post"]
_BH["description"] = _BH["description"] + " " + _V300 + _BP3["byHand"]
