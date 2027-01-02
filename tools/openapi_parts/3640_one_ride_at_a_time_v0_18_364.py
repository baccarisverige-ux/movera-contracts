# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.364 (job TEN OF TEN,
# contract.json#bookLater.oneRideAtATime): a ride now is refused while the rider's booked ride is going. Words only.
_OR364 = PATHS["/trips"]["post"]["responses"]["409"]
assert "active_trip_exists" in _OR364["description"], "POST /trips says active_trip_exists"
_OR364["description"] += " " + C["bookLater"]["oneRideAtATime"]
