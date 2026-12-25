# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.316: a new saved card gets the
# daily tries of an unpaid ride (contract.json#debtWallet.newCard). Words only, nothing on the wire.
_V316 = " v0.18.316 (contract.json#debtWallet.newCard): "
_o = PATHS["/rider/cards"]["post"]
_o["description"] = _o.get("description", "") + _V316 + C["debtWallet"]["newCard"]["again"]
_p = S["CardDebt"]["properties"]["nextRetryAt"]
_p["description"] = _p.get("description", "") + _V316 + C["debtWallet"]["newCard"]["which"]
