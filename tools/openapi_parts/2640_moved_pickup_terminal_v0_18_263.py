# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.263: a moved pickup names its terminal
# as a booking does (contract.json#pickupWaiting.pickupMove.terminal). Words only.
_pp = PATHS["/trips/{tripId}"]["patch"]
assert "v0.18.263" not in _pp.get("description", "")
_pp["description"] = (_pp.get("description", "") + " v0.18.263: " + C["pickupWaiting"]["pickupMove"]["terminal"]).strip()
