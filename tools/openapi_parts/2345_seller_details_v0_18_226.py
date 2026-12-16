# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.226 P1b (SELLER-DETAILS, fix-plan
# step 10, owner Q3 2026-12-16): the seller of a driver's rides (contract.json#sellerDetails), the fleet's and the legal
# company's VAT number, and the reminder seller_details_missing (its kind and fix target come from contract.json keys).
# Additive; 2330 is v0.18.225.
_SD = C["sellerDetails"]
_V226 = "v0.18.226 (contract.json#sellerDetails): "
assert "SellerDetails" not in S and "/driver/seller-details" not in PATHS
for _n in ("Fleet", "FleetCompany", "LegalCompany"):
    assert "vatNumber" not in S[_n]["properties"], _n + ".vatNumber exists before v0.18.226"
_VAT = lambda d: s(_V226 + d, minLength=2, maxLength=40)
S["Fleet"]["properties"]["vatNumber"] = _VAT("the fleet's VAT number, canonical (sellerDetails.normalise); absent = none. " + _SD["fleetVat"])
S["FleetCompany"]["properties"]["vatNumber"] = _VAT("optional. " + _SD["startCompany"])
S["LegalCompany"]["properties"]["vatNumber"] = _VAT("optional: Movera's VAT number in that country. " + C["legal"]["company"])
S["SellerAddress"] = obj(OrderedDict([
    ("line1", s(minLength=1, maxLength=200)),
    ("postalCode", s(minLength=1, maxLength=20)),
    ("city", s(minLength=1, maxLength=100)),
    ("country", s("ISO 3166-1 alpha-2.", pattern="^[A-Z]{2}$")),
]), ["line1", "country"], _V226 + "A fleet's address is one line (line1 only).", addl=False)
S["SellerDetails"] = obj(OrderedDict([
    ("legalName", s("Company or trade name.", minLength=1, maxLength=120)),
    ("orgNumber", s("Canonical: SE NNNNNN-NNNN, FR 9 or 14 digits, else as typed. Masked (dots but the last 4) for an admin without drivers.viewSensitive on source own.", minLength=1, maxLength=32)),
    ("vatNumber", s("Canonical; absent = none. Masked as orgNumber.", minLength=2, maxLength=40)),
    ("address", ref("SellerAddress")),
]), ["legalName", "orgNumber", "address"], _V226 + _SD["fields"] + " " + _SD["validation"]["SE"] + " " + _SD["validation"]["FR"] + " " + _SD["validation"]["other"], addl=False)
S["SellerAddressInput"] = obj(OrderedDict([
    ("line1", s(maxLength=200)), ("postalCode", s(maxLength=20)), ("city", s(maxLength=100)),
    ("country", s("ISO 3166-1 alpha-2.", pattern="^[A-Za-z]{2}$")),
]), ["line1", "postalCode", "city", "country"], _V226 + "Empty after trimming -> 400 seller_address_required.", addl=False)
S["SellerDetailsInput"] = obj(OrderedDict([
    ("legalName", s("Empty after trimming -> 400 seller_name_required.", maxLength=120)),
    ("orgNumber", s("Checked by the driver's country (sellerDetails.validation).", maxLength=40)),
    ("vatNumber", {"oneOf": [s(maxLength=40), {"type": "null"}], "description": "Optional; null or \"\" = none."}),
    ("address", ref("SellerAddressInput")),
]), ["legalName", "orgNumber", "address"], _V226 + _SD["normalise"], addl=False)
S["SellerDetailsView"] = obj(OrderedDict([
    ("source", s("own = his own details; fleet = his fleet is the seller.", enum=["own", "fleet"])),
    ("editable", b("True only for source own.")),
    ("vatEditable", b("own: true; fleet: true only for the fleet's owner (PUT /driver/fleet/vat-number).")),
    ("missing", b("True while source own has no details (or they were erased).")),
    ("version", i("own: the details' version, 0 while none; fleet: Fleet.version.", minimum=0)),
    ("details", {"oneOf": [ref("SellerDetails"), {"type": "null"}]}),
    ("fleetId", ref("Id")),
    ("sensitiveMasked", b("Admin view: the numbers are masked (no drivers.viewSensitive).")),
]), ["source", "editable", "vatEditable", "missing", "version", "details"], _V226 + _SD["who"] + " " + _SD["driverRead"], addl=False)
S["SellerDetailsCommand"] = obj(OrderedDict([
    ("expectedVersion", i("SellerDetailsView.version he last saw (0 for the first save); stale -> 409 version_mismatch.", minimum=0)),
    ("details", ref("SellerDetailsInput")),
]), ["expectedVersion", "details"], _V226 + _SD["driverWrite"], addl=False)
S["AdminSellerDetailsCommand"] = obj(OrderedDict([
    ("expectedVersion", i(minimum=0)),
    ("details", ref("SellerDetailsInput")),
    ("reason", s("3..500 characters (trimmed); kept in the history and the audit.", maxLength=500)),
]), ["expectedVersion", "details", "reason"], _V226 + _SD["adminWrite"], addl=False)
S["FleetVatNumberCommand"] = obj(OrderedDict([
    ("expectedVersion", i("Fleet.version.", minimum=1)),
    ("vatNumber", {"oneOf": [s(maxLength=40), {"type": "null"}], "description": "null or \"\" removes it."}),
]), ["expectedVersion", "vatNumber"], _V226 + _SD["fleetVat"], addl=False)
S["AdminFleetVatNumberCommand"] = obj(OrderedDict([
    ("expectedVersion", i(minimum=1)),
    ("vatNumber", {"oneOf": [s(maxLength=40), {"type": "null"}]}),
    ("reason", s("3..500 characters (trimmed).", maxLength=500)),
]), ["expectedVersion", "vatNumber", "reason"], _V226 + _SD["adminFleetVat"], addl=False)
S["SellerDetailsChange"] = obj(OrderedDict([
    ("at", ref("Timestamp")),
    ("by", s(enum=["driver", "admin"])),
    ("adminId", ref("Id")),
    ("reason", s(maxLength=500)),
    ("before", {"oneOf": [ref("SellerDetails"), {"type": "null"}], "description": "Fleet history: only vatNumber is meaningful."}),
    ("after", {"oneOf": [ref("SellerDetails"), {"type": "null"}]}),
    ("erased", b("The account was erased; before / after are null.")),
]), ["at", "by", "before", "after"], _V226 + _SD["history"], addl=False)
S["SellerDetailsHistory"] = obj({"items": arr(ref("SellerDetailsChange"), maxItems=200)}, ["items"], _V226 + "newest first, at most 200.", addl=False)
_RS = " Errors: " + ", ".join(_SD["reasons"]) + " (texts: contract.json#sellerDetails.texts.reasons). " + _SD["privacy"]
op("get", "/driver/seller-details", "getDriverSellerDetails", "Who sells his rides: his own seller details or his fleet's", ["driver"], "Driver · Account",
   ok=(200, "SellerDetailsView"), read_only=True, desc=_V226 + _SD["driverRead"] + " " + _SD["who"])
op("put", "/driver/seller-details", "putDriverSellerDetails", "Save his own seller details", ["driver"], "Driver · Account",
   body="SellerDetailsCommand", ok=(200, "SellerDetailsView"), mutation=True, desc=_V226 + _SD["driverWrite"] + " " + _SD["joinFleet"] + _RS)
op("put", "/driver/fleet/vat-number", "putDriverFleetVatNumber", "The fleet owner sets the fleet's VAT number", ["driver"], "Driver · Fleet",
   body="FleetVatNumberCommand", ok=(200, "Fleet"), mutation=True, desc=_V226 + _SD["fleetVat"] + _RS)
op("get", "/admin/drivers/{driverId}/seller-details", "adminGetDriverSellerDetails", "A driver's seller (own details or fleet)", ["admin"], "Admin · People",
   params=[pref("DriverId")], ok=(200, "SellerDetailsView"), read_only=True, permission="drivers.read", desc=_V226 + _SD["adminRead"])
op("put", "/admin/drivers/{driverId}/seller-details", "adminPutDriverSellerDetails", "Save a driver's own seller details (reason, audit)", ["admin"], "Admin · People",
   params=[pref("DriverId")], body="AdminSellerDetailsCommand", ok=(200, "SellerDetailsView"), mutation=True, permission="drivers.activate",
   desc=_V226 + _SD["adminWrite"] + " " + _SD["audit"] + _RS)
op("get", "/admin/drivers/{driverId}/seller-details/history", "adminDriverSellerDetailsHistory", "Every change of a driver's seller details", ["admin"], "Admin · People",
   params=[pref("DriverId")], ok=(200, "SellerDetailsHistory"), read_only=True, permission="drivers.viewSensitive", desc=_V226 + _SD["history"])
op("put", "/admin/fleets/{fleetId}/vat-number", "adminPutFleetVatNumber", "Set a fleet's VAT number (reason, audit)", ["admin"], "Admin · People",
   params=[pref("FleetId")], body="AdminFleetVatNumberCommand", ok=(200, "Fleet"), mutation=True, permission="drivers.activate",
   desc=_V226 + _SD["adminFleetVat"] + " " + _SD["audit"] + _RS)
op("get", "/admin/fleets/{fleetId}/vat-number/history", "adminFleetVatNumberHistory", "Every change of a fleet's VAT number", ["admin"], "Admin · People",
   params=[pref("FleetId")], ok=(200, "SellerDetailsHistory"), read_only=True, permission="drivers.viewSensitive", desc=_V226 + _SD["history"])
S["DriverReminder"]["description"] = (S["DriverReminder"].get("description", "") + " " + _V226 + C["driverOnboarding"]["reminders"]["kinds"]["seller_details_missing"]).strip()
