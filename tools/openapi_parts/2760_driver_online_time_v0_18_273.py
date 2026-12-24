# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.273 (row ND-1): the driver's
# online time per period in GET /driver/earnings (contract.json#driverOnlineTime).
_OT = C["driverOnlineTime"]
_V273 = "v0.18.273 (contract.json#driverOnlineTime): "
assert "onlineMinutes" not in S["EarningsPeriod"]["properties"]
S["EarningsPeriod"]["properties"]["onlineMinutes"] = i(_V273 + _OT["field"] + " " + _OT["counting"] + " " + _OT["periods"] + " " + _OT["unknown"], minimum=0)
_E = PATHS["/driver/earnings"]["get"]
_E["description"] = (_E.get("description", "") + " " + _V273 + "Each period carries onlineMinutes. " + _OT["periods"]).strip()
