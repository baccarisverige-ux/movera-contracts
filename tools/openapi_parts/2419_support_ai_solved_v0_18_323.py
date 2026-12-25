# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.323: Yes or No under the AI's
# answer; before part 2420, which marks the routes a paused rider keeps. The rest of it: part 3230.
_AI = C["supportDesk"]["aiFirst"]
_V323 = "v0.18.323 (contract.json#supportDesk.aiFirst): "
S["TicketSolvedAnswer"] = obj(OrderedDict([("solved", b("Yes = true, No = false."))]), ["solved"], _V323 + _AI["solvedCall"])
op("post", "/support/tickets/{ticketId}/solved", "answerTicketSolved", "Answer the question whether the problem is solved", ["rider", "driver"], "Support",
   params=[pref("TicketId")], body="TicketSolvedAnswer", ok=(200, "SupportTicket"), mutation=True, desc=_V323 + _AI["solvedCall"])
