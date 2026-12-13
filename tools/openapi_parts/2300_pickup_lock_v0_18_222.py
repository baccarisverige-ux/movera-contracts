# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.222 (PICKUP-LOCK): a pin moved on
# the confirm sheet within PricingDocument.pickupLock.meters of the quoted pickup, in the same price area, keeps the price:
# QuoteRequest.lockFromQuoteId, Quote.priceLock, PricingDocument.pickupLock; the quote rules of POST /trips written down
# (contract.json#pickupLock).
_PL = C["pickupLock"]
_QR = _PL["quoteRules"]
_RG = _PL["meterRange"]
_V222 = "v0.18.222 (contract.json#pickupLock): "
assert "lockFromQuoteId" not in S["QuoteRequest"]["properties"] and "priceLock" not in S["Quote"]["properties"]
assert "pickupLock" not in S["PricingDocument"]["properties"] and "PriceLock" not in S
S["QuoteRequest"]["properties"]["lockFromQuoteId"] = {"allOf": [ref("Id")], "description": _V222 + _PL["request"] + " " + _PL["root"] + " " + _PL["notLocked"]}
S["PriceLock"] = obj(OrderedDict([
    ("rootQuoteId", ref("Id")),
    ("meters", i("Straight-line distance from the root quote's pickup, whole metres.", minimum=0, maximum=_RG["max"])),
    ("maxMeters", i("The radius that applied (the root's pricing document).", minimum=1, maximum=_RG["max"])),
]), ["rootQuoteId", "meters", "maxMeters"], _V222 + _PL["locked"] + " " + _PL["lowerPrice"], addl=False)
S["Quote"]["properties"]["priceLock"] = {"allOf": [ref("PriceLock")], "description": _V222 + "present only when the price was kept. " + " ".join(_PL["conditions"]) + " " + _PL["priceArea"]}
_RP = S["Quote"]["properties"]["routePolyline"]
_RP["description"] += " " + _V222 + "absent on a locked quote (priceLock): its route was measured from the old pickup."
S["PricingDocument"]["properties"]["pickupLock"] = obj(OrderedDict([
    ("meters", {**i(_V222 + f"{_RG['min']} to {_RG['max']}, default {_RG['default']}; 0 = off (today exactly).", minimum=_RG["min"], maximum=_RG["max"]), "default": _RG["default"]}),
]), ["meters"], _V222 + _PL["setting"] + " " + _PL["admin"], addl=False)
_QO = PATHS["/quotes"]["post"]
_QO["description"] = (_QO.get("description", "") + " " + _V222 + _PL["request"] + " " + _PL["routing"] + " " + _QR["lifetime"]).strip()
_TO = PATHS["/trips"]["post"]
_TO["description"] = (_TO.get("description", "") + " " + _V222 + _QR["exactMatch"] + " " + _QR["order"] + " Reasons: " + "; ".join(k + " = " + v for k, v in _QR["reasons"].items()) + " " + _PL["booking"]).strip()
