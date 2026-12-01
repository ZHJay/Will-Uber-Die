"""MR-2026-10-28: frozen INV-v1/EW-v1 re-read at the 2026-10-28 price; not observed outcomes.

Fundamentals stay at the 2026-09-25 cutoff (no 2026Q3 release yet). Only the price, the
channel-event log and one new policy sensitivity are new; no frozen parameter is changed.
"""

import json

from phase1_scenarios import ROOT, dcf_equity, ew_status, inv_inputs, inv_scenario, investment_judgment

REFRESH = json.loads((ROOT / "data/derived/2026-10-28/market-refresh.json").read_text(encoding="utf-8"))
PRICE = REFRESH["price"]["value"]
B_ONLY = {"A": 0, "B": 1, "C": 0}


def readings():
    """EW mechanism sets the stance can rest on; M1/M3 held at the frozen reading for Q3."""
    frozen = ew_status()["mechanisms"]
    omitted = [e["ew_event"] for e in REFRESH["events"] if "ew_event" in e]
    return {"frozen_ew": frozen,
            "phoenix_literal": ew_status(events=omitted)["mechanisms"],
            "q3_m2_green": frozen | {"M2": "GREEN"},
            "q3_m2_red": frozen | {"M2": "RED"}}


def uk_vat(name="B"):
    """Per-share change if Uber absorbs every HMT full-fare VAT receipt from 2028 (upper bound)."""
    vat = REFRESH["uk_vat_2028"]
    cost = [0] + [vat["receipts_gbp_mn"][str(y)] * vat["gbpusd"] / 1000 for y in range(2028, 2032)]
    inputs, paths = inv_inputs(name)
    margin = [m - c / gb for m, c, gb in zip(inputs["margin"], cost, paths["gb_bn"])]
    return dcf_equity(**(inputs | {"margin": margin}))["per_share_usd"] - inv_scenario(name)["per_share_usd"]


def refresh(price=PRICE):
    out = {"refresh_id": REFRESH["refresh_id"], "price": price,
           "frozen_price": investment_judgment()["price"], "readings": {}}
    for key, mechanisms in readings().items():
        j = investment_judgment(price, mechanisms=mechanisms)
        out["readings"][key] = {
            "mechanisms": mechanisms, "stance": j["stance"], "margin_of_safety": j["margin_of_safety"],
            "b_only": investment_judgment(price, B_ONLY, mechanisms)["stance"],
            "b_only_line": j["values"]["B"] / (1 + j["margin_of_safety"]),
            "breakeven": j["breakeven"]}
    j = investment_judgment(price)
    out |= {"values": j["values"], "implied_rates": j["implied_rates"],
            "frozen_implied_rates": investment_judgment()["implied_rates"],
            "uk_vat_per_share": {n: uk_vat(n) for n in "ABC"}}
    return out


if __name__ == "__main__":
    print(json.dumps(refresh(), indent=2, ensure_ascii=False))
