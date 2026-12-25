# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.309: the driver's online time in
# GET /driver/earnings (contract.json#driverOnlineTime).
_OT = C["driverOnlineTime"]
assert "onlineSeconds" not in S["EarningsReport"]["properties"]
S["EarningsReport"]["properties"]["onlineSeconds"] = i("v0.18.309 (contract.json#driverOnlineTime): " + " ".join(_OT[k] for k in ("field", "counting", "exactness", "unknown")), minimum=0)
