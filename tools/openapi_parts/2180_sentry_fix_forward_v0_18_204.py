# Runs inside tools/gen_openapi.py in name order with its globals (rule 25 split). v0.18.204 (Fable post-merge review of
# v0.18.201; owner 2026-12-05): a test id reaches at most 3 switch answers per app; "Send network errors" is super only
# (contract.json#sentryTest.testCap, sentryTest.netErrors.permission).
_ST4 = C["sentryTest"]
_V204 = "v0.18.204 (contract.json#sentryTest): "
S["SentrySwitch"]["properties"]["testId"]["description"] += " " + _V204 + _ST4["testCap"]
PATHS["/telemetry/sentry-switch"]["get"]["description"] += " " + _V204 + _ST4["testCap"]
PATHS["/admin/sentry/{app}/test"]["post"]["description"] += " " + _V204 + _ST4["testCap"]
S["AdminSentrySettingsCommand"]["properties"]["netErrors"] = dict(S["AdminSentrySettingsCommand"]["properties"]["netErrors"])
S["AdminSentrySettingsCommand"]["properties"]["netErrors"]["description"] += " " + _V204 + _ST4["netErrors"]["permission"]
PATHS["/admin/sentry/settings"]["put"]["description"] += " " + _V204 + _ST4["netErrors"]["permission"]
