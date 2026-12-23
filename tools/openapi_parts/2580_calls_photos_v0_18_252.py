# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.252 (JOBS-2026-12-23, session D):
# additive, optional. TripProjection.callsOn (contract.json#inAppCalls.callsOn).
assert "callsOn" not in S["TripProjection"]["properties"], "TripProjection.callsOn exists before v0.18.252"
S["TripProjection"]["properties"]["callsOn"] = b(C["inAppCalls"]["callsOn"])
# DriverReminder.documentTypes on a vehicle_photos_needed line (contract.json#driverOnboarding.reminders.photosList).
assert "documentTypes" not in S["DriverReminder"]["properties"], "DriverReminder.documentTypes exists before v0.18.252"
S["DriverReminder"]["properties"]["documentTypes"] = {"type": "array", "items": ref("DocumentType"), "description": C["driverOnboarding"]["reminders"]["photosList"]}
