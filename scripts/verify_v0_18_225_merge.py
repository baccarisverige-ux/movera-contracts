#!/usr/bin/env python3
"""0.18.225 merge check (Fable, 2026-12-15): the card stack released above tag v0.18.224 holds BOTH contracts main's
airport pickup (airportPickup, v0.18.224) and the card payments (cardPayments, v0.18.223), with their openapi parts."""
import json
import os
import sys

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
c = json.load(open(os.path.join(root, "contract.json"), encoding="utf-8"))
problems = []
for key in ("airportPickup", "cardPayments"):
    if not isinstance(c.get(key), dict):
        problems.append(f"contract.json#{key} is missing")
parts = os.listdir(os.path.join(root, "tools", "openapi_parts"))
for part in ("2310_card_payments_v0_18_223.py", "2320_airport_pickup_v0_18_224.py"):
    if part not in parts:
        problems.append(f"tools/openapi_parts/{part} is missing")
api = open(os.path.join(root, "openapi.yaml"), encoding="utf-8").read()
for path in ("/rider/airports:", "/rider/cards:"):
    if path not in api:
        problems.append(f"openapi.yaml has no path {path[:-1]}")
if tuple(int(x) for x in c["version"].split(".")) <= (0, 18, 224):
    problems.append(f"version {c['version']} is not above 0.18.224")
if problems:
    print("v0.18.225 merge: " + "; ".join(problems))
    sys.exit(1)
print("v0.18.225 merge: airportPickup and cardPayments both present: ok")
