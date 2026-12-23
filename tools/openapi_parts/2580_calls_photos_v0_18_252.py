# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.252 (JOBS-2026-12-23, session D):
# additive, optional. TripProjection.callsOn (contract.json#inAppCalls.callsOn).
assert "callsOn" not in S["TripProjection"]["properties"], "TripProjection.callsOn exists before v0.18.252"
S["TripProjection"]["properties"]["callsOn"] = b(C["inAppCalls"]["callsOn"])
