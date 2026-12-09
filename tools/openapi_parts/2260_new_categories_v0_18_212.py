# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.212 (NEW-CATEGORIES): approved vehicle
# features (VehicleFeature, Vehicle.features, VehicleRequest.features, PUT /driver/vehicles/{vehicleId}/features,
# PUT /admin/vehicles/{vehicleId}/features), per-country names / lines / seats / features on VehicleCategoryRule and
# catalog names (contract.json#newCategories). No gender data anywhere.
_NC = C["newCategories"]
_VF = _NC["vehicleFeatures"]
_V212 = "v0.18.212 (contract.json#newCategories): "
assert "VehicleFeature" not in S and "features" not in S["Vehicle"]["properties"] and "features" not in S["VehicleRequest"]["properties"]
assert "/admin/vehicles/{vehicleId}/features" not in PATHS and "/driver/vehicles/{vehicleId}/features" not in PATHS
for _k in ("names", "lines", "seats", "features"):
    assert _k not in S["VehicleCategoryRule"]["properties"], _k
S["VehicleFeature"] = s(_V212 + "A vehicle feature the driver declares and an admin approves. " + _VF["use"], enum=_VF["list"])
S["VehicleFeatureState"] = obj(OrderedDict([
    ("feature", ref("VehicleFeature")),
    ("status", s(enum=_VF["statuses"])),
    ("decidedAt", ref("Timestamp")),
    ("note", s("The admin's note on a rejection.", maxLength=500)),
]), ["feature", "status"], _V212 + _VF["approve"], addl=False)
S["Vehicle"]["properties"]["features"] = arr(ref("VehicleFeatureState"), description=_V212 + _VF["declare"] + " " + _VF["use"])
S["VehicleRequest"]["properties"]["features"] = arr(ref("VehicleFeature"), uniqueItems=True, description=_V212 + _VF["declare"])
S["DriverVehicleFeaturesCommand"] = obj(OrderedDict([
    ("features", arr(ref("VehicleFeature"), uniqueItems=True, description=_VF["declare"])),
]), ["features"], _V212 + "The car's declared features (the whole list).", addl=False)
S["AdminVehicleFeaturesCommand"] = obj(OrderedDict([
    ("expectedVersion", i(minimum=0)),
    ("decisions", arr(obj(OrderedDict([
        ("feature", ref("VehicleFeature")), ("decision", s(enum=["approve", "reject"])), ("note", s(maxLength=500)),
    ]), ["feature", "decision"], addl=False), minItems=1)),
]), ["expectedVersion", "decisions"], _V212 + _VF["approve"], addl=False)
_VCR = S["VehicleCategoryRule"]["properties"]
_VCR["names"] = obj(OrderedDict((l, s(minLength=1, maxLength=40)) for l in ("sv", "en", "fr")), ["sv", "en", "fr"], _V212 + "The shown name in this country. " + _NC["perCountry"], addl=False)
_VCR["lines"] = obj(OrderedDict((l, s(minLength=1, maxLength=80)) for l in ("sv", "en", "fr")), ["sv", "en", "fr"], _V212 + "The sub-line in this country.", addl=False)
_VCR["seats"] = i(_V212 + "The seats the rider sees in this country (absent = the catalog's seats).", minimum=1, maximum=8)
_VCR["features"] = arr(ref("VehicleFeature"), uniqueItems=True, description=_V212 + _VF["use"] + " " + _VF["wheelchair"])
_CC = S["CategoryCatalog"]["properties"]["categories"]["items"]["properties"]
assert "names" not in _CC
_CC["names"] = obj(OrderedDict((l, s(minLength=1, maxLength=40)) for l in ("sv", "en", "fr")), ["sv", "en", "fr"],
                   _V212 + "The country's shown name (VehicleCategoryRule.names of the zone's country); the app shows names[its language] when present, else label. " + _NC["signsRule"], addl=False)
op("put", "/driver/vehicles/{vehicleId}/features", "driverPutVehicleFeatures", "Declare the car's features (ramp, booster seat, pets)", ["driver"], "Driver · Account",
   params=[pref("VehicleId")], body="DriverVehicleFeaturesCommand", ok=(200, "Vehicle"), mutation=True,
   desc=_V212 + _VF["declare"] + " Only the car's driver or its fleet owner; another car is 404 not_found. " + _VF["booster"])
op("put", "/admin/vehicles/{vehicleId}/features", "adminPutVehicleFeatures", "Approve or reject a car's declared features", ["admin"], "Admin · People",
   params=[pref("VehicleId")], body="AdminVehicleFeaturesCommand", ok=(200, "Vehicle"), mutation=True, permission="vehicles.edit",
   desc=_V212 + _VF["approve"] + " " + _VF["use"] + " " + _VF["wheelchair"])
PATHS["/admin/vehicles/{vehicleId}/review"]["post"]["description"] += " " + _V212 + _VF["use"]
