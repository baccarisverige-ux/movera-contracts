# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.194 (owner 2026-12-01 "the route
# must ALWAYS be a real road route, never a straight line", "More Google calls", "the ADMIN panel too"): POST /routes asks
# Google, the wrong-way re-route, roadLines.reroutesPerTrip and the admin trip read's road lines (contract.json#routeEtaEverywhere).
_RE194 = C["routeEtaEverywhere"]
_V194 = "v0.18.194 (contract.json#routeEtaEverywhere): "
_RL = S["DispatchDocument"]["properties"]["liveTraffic"]["properties"]["roadLines"]["properties"]
assert "reroutesPerTrip" not in _RL, "roadLines.reroutesPerTrip exists before v0.18.194"
_RL["reroutesPerTrip"] = {**i(_V194 + _RE194["reroutes"], minimum=0, maximum=20), "default": 8}
PATHS["/routes"]["post"]["description"] = PATHS["/routes"]["post"].get("description", "") + " " + _V194 + _RE194["postRoutes"] + " " + _RE194["neverStraight"]
PATHS["/admin/trips/{tripId}"]["get"]["description"] = PATHS["/admin/trips/{tripId}"]["get"].get("description", "") + " " + _V194 + _RE194["adminRead"]
for _f in ("routePolyline", "legRoute"):
    S["TripProjection"]["properties"][_f]["description"] += " " + _V194 + _RE194["adminRead"]
S["GoogleRoutesBudget"]["properties"]["quotesPerDay"]["description"] += " " + _V194 + "default 1000."
S["GoogleRoutesBudget"]["properties"]["roadLinesPerDay"]["description"] += " " + _V194 + "default 1000."
