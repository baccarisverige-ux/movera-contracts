# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.319: a waiting request says whether
# the driver gets the money or loses it (contract.json#adminApproval.moneyDirection).
_MD = C["adminApproval"]["moneyDirection"]
assert "moneyDirection" not in S["Approval"]["properties"]
S["Approval"]["properties"]["moneyDirection"] = s("v0.18.319 (contract.json#adminApproval.moneyDirection): only on " + ", ".join(_MD["actions"]) + ". " + _MD["rule"] + " " + _MD["unknown"], enum=_MD["values"])
