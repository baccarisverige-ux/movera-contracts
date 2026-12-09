# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.213 DRAFT (rider promotions +
# vouchers, Lane B job 2): Quote.appliedDiscount / betterOfferHint / voucherStatus, QuoteRequest.voucherCode,
# CountryRules.promotions, the admin promotion and voucher endpoints and GET /promotions/mine (contract.json#promotions).
_PR = C["promotions"]
_V213 = "v0.18.213 (contract.json#promotions): "
assert "AppliedDiscount" not in S and "promotions" not in S["CountryRules"]["properties"] and "voucherCode" not in S["QuoteRequest"]["properties"]
assert "/admin/promotions" not in PATHS and "/promotions/mine" not in PATHS
_E = _PR["engine"]
_L = _PR["look"]
_HEX = "^#[0-9A-Fa-f]{6}$"
_LANG3 = obj(OrderedDict([(l, s(maxLength=200)) for l in ("sv", "en", "fr")]), (), addl=False)
_PID = {"name": "promotionId", "in": "path", "required": True, "schema": ref("Id")}

S["AppliedDiscount"] = obj(OrderedDict([
    ("source", s(_E["orderNote"], enum=_E["sources"])),
    ("id", ref("Id")),
    ("amount", {"allOf": [ref("Money")], "description": "The discount: " + _E["roundingNote"] + " " + _E["discountableNote"]}),
    ("percentOff", i(minimum=1, maximum=100)),
    ("cap", {"allOf": [ref("Money")], "description": "The cap per ride it was computed with (kept by the price lock)."}),
    ("paidBy", s(_PR["driver"], enum=["movera"])),
]), ["source", "id", "amount", "percentOff", "paidBy"], _V213 + "the ONE discount of this quote (never stacked). " + _PR["quote"], addl=False)
_Q = S["Quote"]["properties"]
_Q["appliedDiscount"] = {"description": _V213 + "absent or null: no discount.", "oneOf": [ref("AppliedDiscount"), {"type": "null"}]}
_Q["betterOfferHint"] = b(_V213 + _PR["voucherWins"] + " Text: contract.json#promotions.texts.betterOfferHint.")
_Q["voucherStatus"] = s(_V213 + "only when QuoteRequest.voucherCode was sent: applied, or why the code did not apply (the best promotion applies instead).", enum=_PR["voucherStatus"])
S["QuoteRequest"]["properties"]["voucherCode"] = {"description": _V213 + "a voucher code the rider typed (any case). " + _PR["vouchers"]["unique"],
                                                  "oneOf": [s(maxLength=40), {"type": "null"}]}
S["PromotionsSetting"] = obj({"enabled": dflt(b("Off by default in every country document."), False)}, ["enabled"], _V213 + _PR["setting"], addl=False)
S["CountryRules"]["properties"]["promotions"] = ref("PromotionsSetting")

S["PromotionDesignInput"] = obj(OrderedDict([
    ("mediaId", s("The media id of a Home cards upload; nothing else (no URL, no file).", pattern="^[A-Za-z0-9_-]{1,64}$")),
    ("enabled", dflt(b(), True)), ("descriptions", _LANG3),
]), ["mediaId"], _V213 + _PR["designs"], addl=False)
_MINOR = lambda d: i(d + " Minor units of the promotion's currency.", minimum=1)
S["PromotionCreate"] = obj(OrderedDict([
    ("country", s(pattern="^[A-Z]{2}$")), ("zoneIds", arr(ref("Id"), description="Empty = the whole country.")), ("currency", ref("CurrencyCode")),
    ("timeZone", s("The zone's IANA time zone.")), ("names", _LANG3), ("texts", _LANG3),
    ("audience", s(enum=["everyone", "group", "picked"])), ("groupId", ref("Id")), ("pickedRiderIds", arr(ref("Id"))),
    ("percentOff", i(_E["kindsNote"], minimum=1, maximum=100)),
    ("capMinor", _MINOR("Max discount per ride (required).")), ("minFareMinor", i("Min ride part.", minimum=0)),
    ("categoryIds", arr(ref("CategoryId"), description="Empty = every ride type.")),
    ("ridesPerRider", i("Required.", minimum=1)), ("budgetMinor", _MINOR("Total budget (required).")), ("maxRiders", i(minimum=1)),
    ("minDistanceMeters", i(_PR["fraud"]["minDistance"], minimum=0)),
    ("startsLocal", s(_PR["dates"], pattern="^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}$")), ("endsLocal", s(pattern="^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}$")),
    ("bandColour", dflt(s(_L["note"], pattern=_HEX), _L["bandColour"])), ("tagColour", dflt(s(pattern=_HEX), _L["tagColour"])),
    ("showOnHome", dflt(b(), False)), ("designs", arr(ref("PromotionDesignInput"), maxItems=10)),
]), ["country", "currency", "timeZone", "names", "audience", "percentOff", "capMinor", "ridesPerRider", "budgetMinor", "startsLocal", "endsLocal"],
    _V213 + _PR["fraud"]["requiredNote"] + " " + _PR["fraud"]["everyoneNeedsBudget"] + " " + _PR["rolesNote"], addl=False)
S["Promotion"] = obj(OrderedDict([
    ("promotionId", ref("Id")), ("status", s(enum=["draft", "running", "paused", "ended"])), ("pausedReason", {"oneOf": [s(enum=["admin", "budget"]), {"type": "null"}]}),
    ("version", i(minimum=1)), ("startsAt", ref("Timestamp")), ("endsAt", ref("Timestamp")),
    ("paid", ref("Money")), ("held", ref("Money")), ("createdBy", ref("Id")), ("createdAt", ref("Timestamp")),
    *[(k, v) for k, v in S["PromotionCreate"]["properties"].items()],
]), ["promotionId", "status", "version", "country", "currency", "audience", "percentOff", "capMinor", "ridesPerRider", "budgetMinor", "startsAt", "endsAt", "bandColour", "tagColour"],
    _V213 + _PR["counting"], addl=False)
S["PromotionVersionCommand"] = obj({"expectedVersion": i(minimum=1)}, ["expectedVersion"], addl=False)
S["PromotionBudgetCommand"] = obj({"expectedVersion": i(minimum=1), "budgetMinor": i(minimum=1)}, ["expectedVersion", "budgetMinor"], addl=False)
S["PromotionResults"] = obj(OrderedDict([
    ("promotionId", ref("Id")), ("status", s(enum=["draft", "running", "paused", "ended"])), ("pausedReason", {"oneOf": [s(enum=["admin", "budget"]), {"type": "null"}]}),
    ("ridersReached", i(minimum=0)), ("ridersWaiting", i(minimum=0)), ("rides", i(minimum=0)),
    ("discountPaid", ref("Money")), ("held", ref("Money")), ("budgetLeft", ref("Money")),
    ("designs", arr(obj(OrderedDict([("designId", ref("Id")), ("mediaId", s()), ("enabled", b()), ("views", i(minimum=0)), ("taps", i(minimum=0))]),
                        ["designId", "mediaId", "enabled", "views", "taps"], addl=False))),
]), ["promotionId", "status", "ridersReached", "ridersWaiting", "rides", "discountPaid", "held", "budgetLeft", "designs"], _V213 + _PR["admin"], addl=False)
S["PromotionCostReport"] = obj({"rows": arr(obj(OrderedDict([
    ("sourceType", s(enum=["promotion", "voucher"])), ("sourceId", ref("Id")), ("currency", ref("CurrencyCode")), ("rides", i(minimum=0)), ("discount", ref("Money")),
]), ["sourceType", "sourceId", "currency", "rides", "discount"], addl=False))}, ["rows"], _V213 + "Movera's Promotion cost: counted discounts settled in [from, to).", addl=False)
S["VoucherCreate"] = obj(OrderedDict([
    ("code", s(_PR["vouchers"]["unique"], maxLength=40)), ("country", s(pattern="^[A-Z]{2}$")), ("currency", ref("CurrencyCode")), ("timeZone", s()),
    ("promotionId", ref("Id")), ("percentOff", i(minimum=1, maximum=100)), ("capMinor", _MINOR("Required.")), ("minFareMinor", i(minimum=0)),
    ("categoryIds", arr(ref("CategoryId"))), ("maxUsesTotal", i("Required.", minimum=1)), ("maxUsesPerRider", i("Required.", minimum=1)),
    ("budgetMinor", _MINOR("Required.")), ("minDistanceMeters", i(minimum=0)),
    ("startsLocal", s(pattern="^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}$")), ("endsLocal", s(pattern="^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}$")),
]), ["code", "country", "currency", "timeZone", "percentOff", "capMinor", "maxUsesTotal", "maxUsesPerRider", "budgetMinor", "startsLocal", "endsLocal"],
    _V213 + _PR["vouchers"]["note"], addl=False)
S["Voucher"] = obj(OrderedDict([
    ("voucherId", ref("Id")), ("code", s(pattern=_PR["vouchers"]["codePattern"])), ("status", s(enum=["running", "paused", "ended"])),
    ("paid", ref("Money")), ("held", ref("Money")), ("version", i(minimum=1)),
    *[(k, v) for k, v in S["VoucherCreate"]["properties"].items() if k != "code"],
]), ["voucherId", "code", "status", "country", "currency", "percentOff", "capMinor", "maxUsesTotal", "maxUsesPerRider", "budgetMinor"], _V213 + _PR["vouchers"]["note"], addl=False)
S["RiderPromotion"] = obj(OrderedDict([
    ("promotionId", ref("Id")), ("names", _LANG3), ("texts", _LANG3), ("percentOff", i(minimum=1, maximum=100)), ("cap", ref("Money")), ("minFare", ref("Money")),
    ("categoryIds", arr(ref("CategoryId"))), ("ridesLeft", i(minimum=1)), ("endsAt", ref("Timestamp")),
    ("look", obj({"bandColour": s(pattern=_HEX), "tagColour": s(pattern=_HEX)}, ["bandColour", "tagColour"], _L["note"], addl=False)),
]), ["promotionId", "names", "percentOff", "cap", "minFare", "categoryIds", "ridesLeft", "endsAt", "look"], addl=False)
S["RiderPromotions"] = obj(OrderedDict([
    ("promotions", arr(ref("RiderPromotion"))),
    ("home", {"oneOf": [obj(OrderedDict([("promotionId", ref("Id")), ("designs", arr(obj(OrderedDict([("designId", ref("Id")), ("mediaId", s()), ("descriptions", _LANG3)]), ["designId", "mediaId"], addl=False)))]),
                            ["promotionId", "designs"], addl=False), {"type": "null"}]}),
]), ["promotions", "home"], _V213 + _PR["rider"] + " " + _PR["enrolment"], addl=False)

_ADM = "Admin · Promotions"
op("post", "/admin/promotions", "adminCreatePromotion", "Create a promotion (draft)", ["admin"], _ADM, body="PromotionCreate", ok=(201, "Promotion"), mutation=True,
   permission=_PR["roles"]["draft"], desc=_V213 + _PR["admin"] + " " + _PR["rolesNote"])
for _cmd, _what in (("start", "Start (or run again) a promotion"), ("pause", "Pause a running promotion"), ("end", "End a promotion for good")):
    op("post", "/admin/promotions/{promotionId}/" + _cmd, "adminPromotion" + _cmd.capitalize(), _what, ["admin"], _ADM, params=[_PID], body="PromotionVersionCommand",
       ok=(200, "Promotion"), mutation=True, permission=_PR["roles"]["senior"], desc=_V213 + _PR["rolesNote"])
op("put", "/admin/promotions/{promotionId}/budget", "adminPromotionBudget", "Change a promotion's total budget", ["admin"], _ADM, params=[_PID], body="PromotionBudgetCommand",
   ok=(200, "Promotion"), mutation=True, permission=_PR["roles"]["senior"], desc=_V213 + _PR["counting"])
op("get", "/admin/promotions/{promotionId}/results", "adminPromotionResults", "Results of a promotion", ["admin"], _ADM, params=[_PID], ok=(200, "PromotionResults"),
   permission="riders.read", read_only=True, desc=_V213 + _PR["admin"])
op("get", "/admin/promotions/cost", "adminPromotionCost", "Promotion cost per promotion and voucher", ["admin"], _ADM,
   params=[{**q("from", ref("Timestamp")), "required": True}, {**q("to", ref("Timestamp")), "required": True}], ok=(200, "PromotionCostReport"),
   permission="finance.read", read_only=True, desc=_V213 + _PR["driver"])
op("post", "/admin/vouchers", "adminCreateVoucher", "Create a voucher code", ["admin"], _ADM, body="VoucherCreate", ok=(201, "Voucher"), mutation=True,
   permission=_PR["roles"]["draft"], desc=_V213 + _PR["vouchers"]["note"] + " " + _PR["vouchers"]["unique"])
op("get", "/promotions/mine", "riderMyPromotions", "The rider's own promotions and the Home card", ["rider"], "Rider · Booking", ok=(200, "RiderPromotions"),
   read_only=True, desc=_V213 + _PR["rider"])
