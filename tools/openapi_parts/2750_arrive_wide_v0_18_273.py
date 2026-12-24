# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.273 (LOC-3): the Arrived tap is
# judged on the place that comes with it; up to 300 m wide when the last good place backs it; marked for the admin
# (contract.json#arriveWide).
_AW = C["arriveWide"]
_V273 = "v0.18.273 (contract.json#arriveWide): "
_MARK = obj(OrderedDict([
    ("accuracy", i("Width of the tap's place in metres (0 = unknown, judged as 300).", minimum=0)),
    ("goodPlaceMeters", i("Distance of the driver's last good place (accuracy at most 100 m) to the pickup or stop.", minimum=0)),
    ("goodPlaceAgeSeconds", i("Age of that good place at the tap (server time).", minimum=0)),
]), ["accuracy", "goodPlaceMeters", "goodPlaceAgeSeconds"], _V273 + _AW["mark"])
for _n in ("Waiting", "StopVisit"):
    assert "arrivedOnWide" not in S[_n]["properties"], _n
    S[_n]["properties"]["arrivedOnWide"] = _MARK
_RULE = " ".join(_AW[k] for k in ("judge", "good", "wide", "farGood", "fresh", "oldApps", "storedPlace", "waitStart", "refusals"))
for _p in ("/trips/{tripId}/arrive", "/driver/trips/{tripId}/stops/{stopIndex}/arrive"):
    _o = PATHS[_p]["post"]
    _o["description"] = (_o.get("description", "") + " " + _V273 + _RULE).strip()
