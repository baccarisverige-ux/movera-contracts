# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.320: the approvals page
# (contract.json#adminApproval.page): more on the list and the history, and one request's details.
_AG = C["adminApproval"]["page"]
_VG = "v0.18.320 (contract.json#adminApproval.page): "
_agp = S["Approval"]["properties"]
_agp["requestedByName"] = {"type": "string", "description": _VG + _AG["list"]["names"]}
_agp["decidedByName"] = {"type": "string", "description": _VG + _AG["list"]["names"]}
_agp["reason"] = {"type": "string", "description": _VG + _AG["list"]["reason"]}
_agp["expiresAt"] = {"allOf": [ref("Timestamp")], "description": _VG + _AG["list"]["expiresAt"]}
_agp["closedBy"] = {"type": "string", "enum": ["admin", "changed"], "description": _VG + _AG["list"]["closedBy"]}
_agp["approvedWithOwnCode"] = {"type": "boolean", "description": _VG + _AG["list"]["ownCode"]}
_agp["person"] = {"allOf": [ref("ApprovalPerson")], "description": _VG + _AG["list"]["person"]}
_agp["country"] = {"type": "string", "description": _VG + _AG["list"]["runPeriod"]}
_agp["periodStart"] = {"allOf": [ref("Timestamp")], "description": _VG + _AG["list"]["runPeriod"]}
_agp["periodEnd"] = {"allOf": [ref("Timestamp")], "description": _VG + _AG["list"]["runPeriod"]}
_agl = PATHS["/admin/approvals"]["get"]
_agl["x-permission"] = "overview.read"
_agl["description"] = _VG + _AG["list"]["who"] + " " + _AG["list"]["history"]
_AD = _AG["details"]
S["ApprovalPerson"] = obj({"type": s(enum=["rider", "driver"]), "id": ref("Id"), "firstName": s()}, ["type", "id"])
S["ApprovalRide"] = obj({"tripId": ref("Id"), "at": ref("Timestamp"), "status": s(), "pickupAddress": s(), "dropoffAddress": s(), "price": ref("Money"),
                         "paidByRider": ref("Money"), "paymentMethod": s(), "paymentStatus": s(), "refunded": ref("Money")},
                        ["tripId", "at", "status", "price", "paidByRider", "paymentMethod", "refunded"])
S["ApprovalRide"]["description"] = _VG + _AD["ride"]
S["ApprovalPayout"] = obj({"payoutId": ref("Id"), "driverId": ref("Id"), "driverFirstName": s(), "rides": {"type": "integer", "minimum": 0}, "amount": ref("Money"),
                           "status": s(enum=["pending_approval", "pending", "paid"])}, ["payoutId", "driverId", "rides", "amount", "status"])
S["ApprovalPayouts"] = obj({"items": arr(ref("ApprovalPayout")), "total": arr(ref("Money")), "complete": {"type": "boolean"}}, ["items", "total", "complete"])
S["ApprovalPayouts"]["description"] = _VG + _AD["payouts"]
S["ApprovalDetails"] = obj({"approval": ref("Approval"), "person": {"allOf": [ref("ApprovalPerson")], "description": _AD["person"]}, "ride": ref("ApprovalRide"),
                            "payer": {"type": "string", "enum": ["driver", "movera"], "description": _AD["payer"]}, "payouts": ref("ApprovalPayouts"),
                            "earlier": {**obj({"items": arr(ref("Approval")), "more": {"type": "boolean"}}, ["items", "more"]), "description": _AD["earlier"]}}, ["approval", "earlier"])
op("get", "/admin/approvals/{approvalId}", "adminGetApproval", "One request's details for who decides it", ["admin"], "Admin · Governance",
   params=[pref("ApprovalId")], ok=(200, "ApprovalDetails"), read_only=True, permission="overview.read",
   desc=_VG + _AD["who"] + " " + _AD["errors"])
