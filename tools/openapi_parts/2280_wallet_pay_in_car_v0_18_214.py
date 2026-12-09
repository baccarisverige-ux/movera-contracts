# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.214 (rider wallet for pay-in-car):
# CreateTripRequest.useWalletBalance (per ride, forced on while the balance is negative), TripProjection echoes, Quote.walletPart /
# payInCar, CountryRules.wallet.useOnPayInCar (default off), RiderAppConfig.wallet.useOnPayInCar and
# POST /rider/vouchers/redeem (shape of movera-server draft PR #379) (contract.json#walletPayInCar).
_WP = C["walletPayInCar"]
_WS = _WP["setting"]
_WR = _WP["perRide"]
_WV = _WP["vouchers"]
_V214 = "v0.18.214 (contract.json#walletPayInCar): "
assert "useWalletBalance" not in S["CreateTripRequest"]["properties"] and "wallet" not in S["CountryRules"]["properties"]
assert "useOnPayInCar" not in S["RiderAppConfig"]["properties"]["wallet"]["properties"]
for _k in ("walletPart", "payInCar"):
    assert _k not in S["Quote"]["properties"], _k
S["CreateTripRequest"]["properties"]["useWalletBalance"] = {**b(_V214 + _WR["rule"] + " " + _WR["forcedWhenNegative"] + " " + _WR["settingOff"]), "default": _WR["default"]}
S["TripProjection"]["properties"]["useWalletBalance"] = b(_V214 + "What this trip uses (true while the balance in the trip's currency is below 0). " + _WR["rule"])
S["TripProjection"]["properties"]["useWalletBalanceLocked"] = b(_V214 + _WR["forcedWhenNegative"])
S["Quote"]["properties"]["walletPart"] = {"allOf": [ref("Money")], "description": _V214 + _WP["quote"]}
S["Quote"]["properties"]["payInCar"] = {"allOf": [ref("Money")], "description": _V214 + _WP["quote"] + " " + _WP["formula"]["rule"]}
S["CountryRules"]["properties"]["wallet"] = obj(OrderedDict([
    ("useOnPayInCar", {**b(_V214 + _WS["rule"]), "default": _WS["default"]}),
]), ["useOnPayInCar"], _V214 + _WS["rule"] + " " + _WP["ruleD"], addl=False)
S["RiderAppConfig"]["properties"]["wallet"]["properties"]["useOnPayInCar"] = {**b(_V214 + "From the zone's country (CountryRules.wallet.useOnPayInCar). " + _WS["rule"]), "default": False}
_RC = S["CompletePreview"]["properties"]["cashDue"]
_RC["description"] += " " + _V214 + _WP["formula"]["rule"]
S["Receipt"]["properties"]["walletPaid"] = {"allOf": [ref("Money")], "description": _V214 + _WP["receipt"]}
if "/rider/vouchers/redeem" not in PATHS:  # PROMOTIONS (0.18.213) may define it first; one definition, same shape.
    S["VoucherRedeemCommand"] = obj(OrderedDict([
        ("code", s("The voucher code as typed; the server trims it and makes it upper case.", minLength=1, maxLength=64)),
    ]), ["code"], _V214 + _WV["rule"], addl=False)
    S["VoucherRedeemed"] = obj(OrderedDict([
        ("voucherId", ref("Id")),
        ("code", s("The normalised code.", pattern=_WV["codePattern"])),
        ("credited", {"allOf": [ref("Money")], "description": "What this voucher put in the wallet (the first redeem's amount when alreadyRedeemed)."}),
        ("balance", {"allOf": [ref("Money")], "description": "The wallet balance in the voucher's currency after the credit."}),
        ("redeemedAt", ref("Timestamp")),
        ("alreadyRedeemed", b("true = this rider redeemed this code before: same answer, no second credit.")),
    ]), ["voucherId", "code", "credited", "balance", "redeemedAt", "alreadyRedeemed"], _V214 + _WV["rule"], addl=False)
    _E = _WV["errors"]
    op("post", "/rider/vouchers/redeem", "redeemRiderVoucher", "Redeem a voucher code into the Movera balance", ["rider"], "Rider · Payments",
       body="VoucherRedeemCommand", ok=(200, "VoucherRedeemed"), mutation=True,
       desc=_V214 + _WV["rule"] + " Refusals: " + "; ".join(f"{k} ({v['status']} {v['code']}: {v['when']})" for k, v in _E.items()) + ". " + _WP["ruleD"])
