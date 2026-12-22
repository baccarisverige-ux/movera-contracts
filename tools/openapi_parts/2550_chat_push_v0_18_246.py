# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.246: one optional setting, one optional field for admins.
# A push for a new chat message while the reader's app is away (contract.json#chat.awayPush).
S["ChatSettings"]["properties"]["awayPush"] = {"type": "object", "description": C["chat"]["settings"]["fields"]["awayPush"], "default": C["configDefaults"]["chat"]["awayPush"],
                                               "properties": {k: {"type": "boolean", "default": False, "description": "Push to the " + k + "."} for k in ("driver", "rider")}}
# The same later ride booked again (contract.json#bookLater.sameAgain).
PATHS["/trips"]["post"]["description"] += " " + C["bookLater"]["sameAgain"]
