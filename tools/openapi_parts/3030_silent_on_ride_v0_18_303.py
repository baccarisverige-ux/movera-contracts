# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.303 (SAFETY): the driver's phone
# silent on a ride (contract.json#silentOnRide): two zone settings; DriverSilentAlert also before pickup.
_SOR = C["silentOnRide"]
_V303 = "v0.18.303 (contract.json#silentOnRide): "
_AO303 = S["DriverAppConfig"]["properties"]["offers"]["properties"]["autoOffline"]["properties"]
assert "silentRideOn" not in _AO303 and "silentRideMinutes" not in _AO303
_R303 = _SOR["settingRanges"]["silentRideMinutes"]
assert C["configDefaults"]["silentRideMinutes"] == _R303["default"] and C["configDefaults"]["silentRideOn"] is False
_AO303["silentRideOn"] = {**b(_V303 + _SOR["beforePickup"] + " " + _SOR["settings"]), "default": False}
_AO303["silentRideMinutes"] = {**i(_V303 + _SOR["settings"], minimum=_R303["min"], maximum=_R303["max"]), "default": _R303["default"]}
S["TripProjection"]["properties"]["driverSilentAlert"]["description"] += " " + _V303 + _SOR["mark"]
S["DriverSilentAlert"]["description"] += " " + _V303 + _SOR["mark"]
S["DriverSilentAlert"]["required"] = [k for k in S["DriverSilentAlert"]["required"] if k != "autoFailAt"]
