# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.299: the staff ticket list carries
# each ticket's newest message; a reopened ticket tells its owner (contract.json#supportDesk.staffLastWords, reopenNotice).
_SW = C["supportDesk"]["staffLastWords"]
_RN = C["supportDesk"]["reopenNotice"]
_V299 = "v0.18.299 (contract.json#supportDesk.staffLastWords): "
_LM = S["SupportTicket"]["properties"]["lastMessage"]
_LM["description"] += " " + _V299 + _SW["rule"] + " " + _SW["notesNever"]
_AL = PATHS["/admin/tickets"]["get"]
_AL["description"] = (_AL.get("description", "") + " " + _V299 + _SW["rule"] + " " + _SW["readsNothing"]).strip()
_RO = PATHS["/admin/tickets/{ticketId}/reopen"]["post"]
_RO["description"] = (_RO.get("description", "") + " v0.18.299 (contract.json#supportDesk.reopenNotice): " + _RN["rule"] + " " + _RN["never"]).strip()
