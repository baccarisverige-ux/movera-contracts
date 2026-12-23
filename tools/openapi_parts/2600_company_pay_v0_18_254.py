# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.254: who a payout is paid to
# (contract.json#companyPay). Additive, optional.
_CP = C["companyPay"]
assert "PayoutPayee" not in S and "payee" not in S["Payout"]["properties"], "Payout.payee exists before v0.18.254"
S["PayoutPayee"] = obj(OrderedDict([
    ("kind", s("driver: the driver's own money; company: a company's payout.", enum=["driver", "company"])),
    ("fleetId", dict(ref("Id"), description="kind company only: the company (Fleet.fleetId).")),
    ("name", s("The driver's name, or the company's name (Fleet.name)."))]),
    ["kind", "name"], "v0.18.254: " + _CP["payee"])
S["PayoutMemberLine"] = obj(OrderedDict([
    ("driverId", ref("Id")), ("driverName", s()), ("amount", ref("Money")), ("tripCount", i(minimum=0))]),
    ["driverId", "driverName", "amount", "tripCount"], "v0.18.254: one member's part of a company payout. " + _CP["companyPayout"])
S["Payout"]["properties"]["payee"] = {"allOf": [ref("PayoutPayee")], "description": "v0.18.254, optional: whom the payout is paid to. " + _CP["memberView"]}
S["Payout"]["properties"]["memberLines"] = arr(ref("PayoutMemberLine"), description="v0.18.254, optional, company payouts only, owner and admin views: " + _CP["ownerView"])
