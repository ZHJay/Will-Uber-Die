"""As-of-2026-09-25 illustrative R/G, city and V scenarios; not observed outcomes."""

import csv
from datetime import date
from decimal import Decimal
from math import isfinite
from pathlib import Path


ROOT = Path(__file__).resolve().parent
T0 = date(2026, 9, 24)
HISTORY = ROOT / "data/frozen/2026-09-25/group-history.csv"
# Numeric IDs, identity, units and source locators: docs/p1-input-register.zh-CN.md (P1-v1).
EVAL_PERIODS = ("2026Q3", "2026Q4", "2027Q1", "2027Q2")
R_LIMITS = {"gross_bookings": .90, "gaap_operating_income": .80,
            "operating_cash_flow": .75}
HIST_PERIODS = ("2025Q3", "2025Q4", "2026Q1", "2026Q2")


def _finite(*values):
    if not all(isfinite(value) for value in values):
        raise ValueError("numeric inputs must be finite")


def history():
    with HISTORY.open(newline="", encoding="utf-8") as stream:
        return {(r["period"], r["metric"]): int(r["normalized_value"])
                for r in csv.DictReader(stream) if r["status"] == "actual"}


def forecast_g(scale=1):
    """Frozen G path times an explicitly hypothetical realization multiplier."""
    _finite(scale)
    if scale < 0:
        raise ValueError("negative bookings")
    h = history()
    rate = 59250 / h["2025Q3", "gross_bookings"]
    return [59250 * scale] + [h[q, "gross_bookings"] * rate * scale
                              for q in ("2025Q4", "2026Q1", "2026Q2")]


def proxy_r(factors):
    """TTM level sensitivity only; cannot be used as an actual R verdict."""
    if len(factors) != 3:
        raise ValueError("three nonnegative scale factors required")
    _finite(*factors)
    if any(x < 0 for x in factors):
        raise ValueError("three nonnegative scale factors required")
    return tuple(f >= floor for f, floor in zip(factors, (.90, .80, .75)))


def _observations(rows, metrics, as_of):
    """Validate an observation stream; no facts are inferred from scenario values."""
    try:
        cutoff = date.fromisoformat(as_of)
    except (TypeError, ValueError):
        raise ValueError("as_of must be an ISO calendar date")
    values = {}
    kinds = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("observation must be a mapping")
        period, metric = row.get("period"), row.get("metric")
        key = (period, metric)
        if period not in EVAL_PERIODS or metric not in metrics or key in values:
            raise ValueError("unexpected or duplicate quarterly observation")
        if row.get("unit") != "USD million" or type(row.get("comparable")) is not bool:
            raise ValueError("observation unit/comparability must be explicit")
        value = row.get("value")
        if value is not None:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError("observation value must be numeric or null")
            _finite(value)
            if metric == "gross_bookings" and value < 0:
                raise ValueError("negative gross bookings")
        if (value is None or not row["comparable"]) and (
                not isinstance(row.get("reason"), str) or not row["reason"].strip()):
            raise ValueError("missing/incomparable observation requires a reason")
        kind = row.get("kind")
        if kind not in ("actual", "scenario"):
            raise ValueError("observation kind must be actual or scenario")
        kinds.add(kind)
        if kind == "actual":
            if not all(isinstance(row.get(field), str) and row[field].strip()
                       for field in ("source_id", "locator", "available_on")):
                raise ValueError("actual needs source, locator and availability date")
            try:
                available = date.fromisoformat(row["available_on"])
            except ValueError:
                raise ValueError("invalid availability date")
            year, quarter = int(period[:4]), int(period[-1])
            end_month = 3 * quarter
            quarter_end = date(year, end_month, 31 if end_month in (3, 12) else 30)
            if available <= date(2026, 9, 25) or available < quarter_end or available > cutoff:
                raise ValueError("actual was not available at the stated cutoff")
        elif not isinstance(row.get("assumption_id"), str) or not row["assumption_id"].strip():
            raise ValueError("scenario needs an assumption ID")
        values[key] = row
    if len(kinds) > 1:
        raise ValueError("actual and scenario observations must be evaluated separately")
    return values, "scenario" in kinds


def _verdict(quarters, missing, scenario, failed, complete):
    decision = "FAIL" if failed else "PASS" if complete and not missing else "UNDETERMINED"
    return {"status": "CONDITIONAL" if scenario else decision,
            "conditional_result": decision if scenario else None,
            "output_identity": "conditional_scenario" if scenario else "formal_rgv_verdict" if
            decision != "UNDETERMINED" else "undetermined",
            "quarters": quarters, "missing": missing}


def evaluate_r(rows, as_of="2026-09-25"):
    """RGV-v1 R; rows are new quarterly observations, not the frozen history."""
    values, scenario = _observations(rows, R_LIMITS, as_of)
    h = history()
    baseline = {m: sum(h[p, m] for p in HIST_PERIODS) for m in R_LIMITS}
    lines = {m: float(Decimal(baseline[m]) * Decimal(str(floor))) if baseline[m] > 0 else None
             for m, floor in R_LIMITS.items()}
    quarters, missing = [], []
    failed = False
    previous = {m: False for m in R_LIMITS}
    for i, period in enumerate(EVAL_PERIODS):
        quarter = {"period": period}
        for metric in R_LIMITS:
            window = (HIST_PERIODS + EVAL_PERIODS)[i + 1:i + 5]
            observed = [values.get((p, metric)) for p in window if p in EVAL_PERIODS]
            gap = [p + "/" + metric + ": " + (r.get("reason", "unobserved") if r else "unobserved")
                   for p, r in zip((p for p in window if p in EVAL_PERIODS), observed)
                   if r is None or r["value"] is None or not r["comparable"]]
            if baseline[metric] <= 0:
                gap.append(metric + ": nonpositive LR requires a new decision rule")
            missing.extend(gap)
            ttm = (sum(h[p, metric] for p in window if p in HIST_PERIODS)
                   + sum(r["value"] for r in observed)) if not gap else None
            breach = Decimal(str(ttm)) < Decimal(str(lines[metric])) if ttm is not None else None
            failed |= previous[metric] and breach is True
            previous[metric] = breach is True
            quarter[metric] = {"ttm": ttm, "breach": breach, "limit": lines[metric],
                               "unit": "USD million", "window": list(window),
                               "observation_ids": [(r.get("assumption_id" if scenario else "source_id")
                                                    if r else None) for r in observed]}
        quarters.append(quarter)
    result = _verdict(quarters, list(dict.fromkeys(missing)), scenario, failed,
                      len(values) == len(EVAL_PERIODS) * len(R_LIMITS))
    result.update(track="R", rule_version="RGV-v1", data_version="2026-09-25", as_of=as_of,
                  baseline=baseline, reverse_lines=lines)
    return result


def evaluate_g(rows, as_of="2026-09-25"):
    """RGV-v1 G; nominal group Gross Bookings against the frozen one-year path."""
    values, scenario = _observations(rows, ("gross_bookings",), as_of)
    path = dict(zip(EVAL_PERIODS, forecast_g()))
    quarters, missing = [], []
    failed = previous = False
    for period in EVAL_PERIODS:
        r = values.get((period, "gross_bookings"))
        if r is None or r["value"] is None or not r["comparable"]:
            missing.append(period + "/gross_bookings: " +
                           (r.get("reason", "unobserved") if r else "unobserved"))
            breach = gap = None
        else:
            gap = r["value"] / path[period] - 1
            breach = r["value"] < path[period] * .95
        failed |= previous and breach is True
        previous = breach is True
        quarters.append({"period": period, "actual_or_scenario": r["value"] if r else None,
                         "gap": gap, "breach": breach, "lower_line": path[period] * .95,
                         "unit": "USD million", "observation_id":
                         (r.get("source_id") if not scenario else r.get("assumption_id")) if r else None})
    result = _verdict(quarters, missing, scenario, failed, len(values) == len(EVAL_PERIODS))
    result.update(track="G", rule_version="RGV-v1", data_version="2026-09-25", as_of=as_of, path=path)
    return result


def city(vehicles, trips_per_day, uber_per_trip, human_per_trip, cannibalized,
         fixed_per_vehicle, guarantee, available_hours=16, cycle_hours=1.5):
    """Annual Uber-channel incremental contribution in USD; no claim of causal identification."""
    _finite(vehicles, trips_per_day, uber_per_trip, human_per_trip, cannibalized,
            fixed_per_vehicle, guarantee, available_hours, cycle_hours)
    if (vehicles < 0 or trips_per_day < 0 or fixed_per_vehicle < 0 or guarantee < 0
            or not 0 <= cannibalized <= 1 or available_hours <= 0 or cycle_hours <= 0
            or trips_per_day * cycle_hours > available_hours):
        raise ValueError("invalid city inputs or shared vehicle-hour capacity exceeded")
    trips = vehicles * trips_per_day * 365
    return {"av_trips": trips,
            "uber_increment": trips * (uber_per_trip - human_per_trip * cannibalized)
            - vehicles * fixed_per_vehicle - guarantee,
            "break_even_per_trip": human_per_trip * cannibalized
            + (vehicles * fixed_per_vehicle + guarantee) / trips if trips else None}


def city_ledger(vehicles, hours_per_day, availability, uber_trips_per_day,
                direct_trips_per_day, uber_cycle_hours, direct_cycle_hours,
                uber_price, settlement, uber_variable_cost, fleet_variable_cost,
                direct_price, direct_variable_cost, fixed_transfer, uber_fixed_cost,
                fleet_fixed_cost, human_contribution, human_baseline,
                uber_outside_profit, fleet_outside_profit):
    """One fleet's annual conditional books in USD; daily trips share the same vehicles.

    fixed_transfer is fleet-to-Uber (negative for an Uber-paid guarantee).
    Fixed costs include their respective capital/insurance obligations once.
    """
    inputs = locals()
    if any(type(v) not in (int, float) for v in inputs.values()):
        raise ValueError("city inputs must be numeric, not missing or boolean")
    _finite(*inputs.values())
    if (vehicles < 0 or hours_per_day <= 0 or not 0 <= availability <= 1
            or any(inputs[k] < 0 for k in (
                "uber_trips_per_day", "direct_trips_per_day", "uber_price",
                "uber_variable_cost", "fleet_variable_cost", "direct_price",
                "direct_variable_cost", "uber_fixed_cost", "fleet_fixed_cost"))
            or uber_cycle_hours <= 0 or direct_cycle_hours <= 0):
        raise ValueError("invalid city volume, time, availability, price or cost")
    used = uber_trips_per_day * uber_cycle_hours + direct_trips_per_day * direct_cycle_hours
    capacity = hours_per_day * availability
    if used > capacity:
        raise ValueError("shared vehicle-hour capacity exceeded")
    qa, qd = vehicles * uber_trips_per_day * 365, vehicles * direct_trips_per_day * 365
    av_contribution = qa * (settlement - uber_variable_cost)
    transfer = qa * settlement + fixed_transfer
    uber = av_contribution + human_contribution + fixed_transfer - uber_fixed_cost
    fleet_uber = qa * (uber_price - settlement - fleet_variable_cost)
    fleet_direct = qd * (direct_price - direct_variable_cost)
    fleet = fleet_uber + fleet_direct - fixed_transfer - fleet_fixed_cost
    # Strip only the settlement; the direct channel and human book remain in their
    # respective outside options. This is a static range, not an equilibrium.
    au = uber - transfer
    af = fleet + transfer
    lower, upper = uber_outside_profit - au, af - fleet_outside_profit
    return {"track": "city", "rule_version": "P3-v1", "as_of": "2026-09-25",
            "output_identity": "conditional_scenario", "unit": "USD/year",
            "assumption_id": "A-CITY-P3-LEDGER", "inputs": inputs,
            "av_trips": qa, "direct_trips": qd, "hours_used_per_day": used * vehicles,
            "hours_available_per_day": capacity * vehicles,
            "av_contribution": av_contribution,
            "average_av_contribution": av_contribution / qa if qa else None,
            "human_contribution": human_contribution, "human_baseline": human_baseline,
            "settlement_total": transfer, "fleet_uber_contribution": fleet_uber,
            "fleet_direct_contribution": fleet_direct,
            "uber_profit": uber, "fleet_profit": fleet, "joint_profit": uber + fleet,
            "uber_increment": uber - human_baseline,
            "break_even_av_contribution":
                (human_baseline - human_contribution - fixed_transfer + uber_fixed_cost) / qa
                if qa else None,
            "settlement_range": {"min": lower, "max": upper, "surplus": upper - lower}}


def city_sensitivity(vehicles, daily_trips, av_contributions, human_per_trip,
                     cannibalized, fixed_per_vehicle, guarantee,
                     available_hours=16, cycle_hours=1.5):
    """Conditional Uber-side grid, not identified bounds or observed economics."""
    daily_trips, av_contributions = list(daily_trips), list(av_contributions)
    if not daily_trips or not av_contributions:
        raise ValueError("sensitivity axes cannot be empty")
    cells = []
    for trips in daily_trips:
        for contribution in av_contributions:
            inputs = (vehicles, trips, contribution, human_per_trip, cannibalized,
                      fixed_per_vehicle, guarantee, available_hours, cycle_hours)
            if any(type(v) not in (int, float) for v in inputs):
                raise ValueError("sensitivity inputs must be numeric")
            _finite(*inputs)
            if trips * cycle_hours > available_hours and (trips >= 0 and cycle_hours > 0
                    and available_hours > 0):
                # Validate every other dimension even for an infeasible grid cell.
                city(vehicles, 0, contribution, human_per_trip, cannibalized,
                     fixed_per_vehicle, guarantee, available_hours, cycle_hours)
                cells.append({"daily_trips": trips, "av_contribution_per_trip": contribution,
                              "capacity_status": "INFEASIBLE", "av_trips": None,
                              "uber_increment": None, "break_even_per_trip": None})
                continue
            result = city(*inputs)
            cells.append({"daily_trips": trips, "av_contribution_per_trip": contribution,
                          "capacity_status": "FEASIBLE_UPPER_BOUND", **result})
    return {"track": "city", "rule_version": "P3-v1", "as_of": "2026-09-25",
            "output_identity": "conditional_scenario", "unit": "USD/year",
            "assumption_id": "A-CITY-PARAM",
            "inputs": {"vehicles": vehicles, "human_per_trip": human_per_trip,
                       "cannibalized": cannibalized,
                       "fixed_per_vehicle": fixed_per_vehicle, "guarantee": guarantee,
                       "available_hours": available_hours, "cycle_hours": cycle_hours},
            "axes": {"daily_trips": daily_trips, "av_contributions": av_contributions},
            "cells": cells, "identified_bounds": None,
            "missing_reason": "No public comparable city/contract parameter bounds"}


def causal_readiness():
    """P3 evidence gate; no public comparable TX/GA control is registered."""
    return {"track": "city_causality", "status": "NO-GO", "as_of": "2026-09-25",
            "output_identity": "causal_gate", "missing": [
                "same_city_period_common_ODD", "deduplicated_channel_trips_and_demand",
                "realized_prices_and_subsidies", "effective_shared_vehicle_hours",
                "human_order_displacement", "actual_settlement_and_cost_responsibility",
                "comparable_control", "pre_trends_and_overlap"]}


SCENARIOS = {
    "base": {"growth": (.16, .14, .12, .10, .08), "margin": (.145, .16, .175, .185, .19),
             "tax": .24, "capex": .008, "nwc": .02, "wacc": .105, "terminal": .025,
             "cash_reserve": 1, "investment_haircut": .30},
    "prudent": {"growth": (.13, .11, .09, .07, .05), "margin": (.125, .135, .145, .155, .16),
                "tax": .26, "capex": .012, "nwc": .03, "wacc": .12, "terminal": .015,
                "cash_reserve": 1.5, "investment_haircut": .50},
}


def valuation(case, av_net_pv=0, dh_net_pv=0, wacc=None):
    """USD bn; AV and DH arguments are *net incremental PV*, not gross checks written."""
    _amounts(av_net_pv=av_net_pv, dh_net_pv=dh_net_pv)
    r = valuation_scenario(case, wacc=wacc)
    return {"ev": r["operating_ev_bn"], "bridge": r["capital_bridge_bn"],
            "shares": r["shares_bn"], "terminal_fraction": r["terminal_fraction"],
            "per_share": (r["equity_bn"] + av_net_pv + dh_net_pv) / r["shares_bn"]}


def _amounts(**amounts):
    if any(type(v) not in (int, float) for v in amounts.values()):
        raise ValueError("amounts must be numeric USD billion, not missing or boolean")
    _finite(*amounts.values())


def av_increment(payments_pv_bn, recoveries_pv_bn, acquired_assets_pv_bn,
                 included_in_fcff_pv_bn, included_in_bridge_pv_bn, *, unit="USD billion PV"):
    """Additional AV PV only: payments and recoveries must exclude the existing model."""
    amounts = locals()
    amounts.pop("unit")
    _amounts(**amounts)
    if (unit != "USD billion PV" or min(amounts.values()) < 0
            or included_in_fcff_pv_bn or included_in_bridge_pv_bn):
        raise ValueError("AV amounts must be nonnegative and incremental to FCFF/bridge")
    return {"kind": "AV", "unit": "USD billion PV", "assumption_id": "A-V-AV-NET",
            **amounts,
            "net_pv_bn": recoveries_pv_bn + acquired_assets_pv_bn - payments_pv_bn}


def dh_increment(business_pv_bn, residual_net_cash_pv_bn, disposal_pv_bn,
                 purchase_pv_bn, fees_pv_bn, minority_pv_bn, ssw_loan_out_pv_bn,
                 ssw_loan_recovery_pv_bn, old_investment_pv_bn, *, unit="USD billion PV"):
    """Post-close gross acquired value less payments AND the old DH bridge holding."""
    amounts = locals()
    amounts.pop("unit")
    _amounts(**amounts)
    if (unit != "USD billion PV" or min(business_pv_bn, disposal_pv_bn, purchase_pv_bn, fees_pv_bn,
            minority_pv_bn, ssw_loan_out_pv_bn, ssw_loan_recovery_pv_bn) < 0
            or ssw_loan_recovery_pv_bn > ssw_loan_out_pv_bn
            or old_investment_pv_bn <= 0):
        raise ValueError("DH gross assets, costs and replaced holding must be paired")
    return {"kind": "DH", "unit": "USD billion PV", "assumption_id": "A-V-DH-NET",
            **amounts,
            "net_pv_bn": (business_pv_bn + residual_net_cash_pv_bn + disposal_pv_bn
                          - purchase_pv_bn - fees_pv_bn - minority_pv_bn
                          - ssw_loan_out_pv_bn + ssw_loan_recovery_pv_bn
                          - old_investment_pv_bn)}


def valuation_scenario(case, av=None, dh=None, wacc=None):
    """P4-v1 dated, conditional USD-bn DCF; transactions require paired ledgers."""
    for event, kind, builder, keys in (
        (av, "AV", av_increment, ("payments_pv_bn", "recoveries_pv_bn",
                               "acquired_assets_pv_bn", "included_in_fcff_pv_bn",
                               "included_in_bridge_pv_bn")),
        (dh, "DH", dh_increment, ("business_pv_bn", "residual_net_cash_pv_bn",
                                 "disposal_pv_bn", "purchase_pv_bn", "fees_pv_bn",
                                 "minority_pv_bn", "ssw_loan_out_pv_bn",
                                 "ssw_loan_recovery_pv_bn", "old_investment_pv_bn"))):
        if event is not None:
            if not isinstance(event, dict) or set(event) != {"kind", "unit", "assumption_id",
                                                       "net_pv_bn", *keys}:
                raise ValueError("transaction needs complete paired PV components")
            if event != builder(*(event[k] for k in keys)):
                raise ValueError("transaction net PV does not reconcile")
    av_value = av["net_pv_bn"] if av is not None else 0
    dh_value = dh["net_pv_bn"] if dh is not None else 0
    _amounts(av_net_pv_bn=av_value, dh_net_pv_bn=dh_value)
    a = SCENARIOS[case]
    _finite(*a["growth"], *a["margin"], *(value for key, value in a.items()
                                         if key not in ("growth", "margin")))
    w = a["wacc"] if wacc is None else wacc
    _amounts(wacc=w)
    g = a["terminal"]
    if w <= g:
        raise ValueError("WACC must exceed terminal growth")
    revenue = 55.227  # 2026E proxy: 2025Q3-2026Q2 reported TTM, not full-year guidance
    stub_components = {"after_tax_ebit": 6.7 * (1 - a["tax"]) * 98 / 365,
                       "depreciation_addback": revenue * .014 * 98 / 365,
                       "capex": -revenue * a["capex"] * 98 / 365,
                       "change_in_nwc": 0}
    stub = sum(stub_components.values())
    flows = []
    cash_flows = []
    stub_day = date(2026, 12, 31)
    stub_discount = (1 + w) ** (-98 / 365)
    cash_flows.append({"date": stub_day.isoformat(), "days_from_valuation": 98,
                       "revenue_bn": None, "ebit_bn": None, "fcff_bn": stub,
                       "fcff_components_bn": stub_components,
                       "discount_factor": stub_discount, "pv_bn": stub * stub_discount,
                       "assumption_id": "A-V-STUB",
                       "missing_reason": "2026E full-year EBIT/revenue unknown; TTM run-rate proxy"})
    for year, rate, margin in zip(range(2027, 2032), a["growth"], a["margin"]):
        before = revenue
        revenue *= 1 + rate
        components = {"after_tax_ebit": revenue * margin * (1 - a["tax"]),
                      "depreciation_addback": revenue * .014,
                      "capex": -revenue * a["capex"],
                      "change_in_nwc": -(revenue - before) * a["nwc"]}
        flow = sum(components.values())
        flows.append(flow)
        days = (date(year, 12, 31) - T0).days
        discount = (1 + w) ** (-days / 365)
        cash_flows.append({"date": date(year, 12, 31).isoformat(),
                           "days_from_valuation": days, "revenue_bn": revenue,
                           "ebit_bn": revenue * margin, "fcff_bn": flow,
                           "fcff_components_bn": components, "discount_factor": discount,
                           "pv_bn": flow * discount, "assumption_id": "A-V-FCFF",
                           "missing_reason": "future cash flow is a research assumption, not actual"})
    terminal = flows[-1] * (1 + g) / (w - g) / (1 + w) ** ((date(2031, 12, 31) - T0).days / 365)
    ev = sum(row["pv_bn"] for row in cash_flows) + terminal
    shares = 2.042560121 + (2.050225 - 2.036458)  # July point + Q2 weighted spread proxy
    components = {"unrestricted_cash_and_short_investments": 5.391,
                  "operating_cash_reserve": -a["cash_reserve"],
                  "other_investments_after_haircut": 8.759 * (1 - a["investment_haircut"]),
                  "dh_equity_and_trs_after_haircut": (3.773 + 1.5) * (1 - a["investment_haircut"]),
                  "debt": -12.723, "minority": -1.083,
                  "euro_note_cash_and_debt_net": (4.453 - 4.5) * 1.1367}
    bridge = sum(components.values())
    if dh is not None and dh["old_investment_pv_bn"] != components["dh_equity_and_trs_after_haircut"]:
        raise ValueError("DH must replace the old equity/TRS already in this case's bridge")
    required = (76.142 if case == "base" else 69.22) * shares - ev - bridge
    return {"track": "V", "rule_version": "RGV-v1", "scenario_version": "P4-v1/V-input-v3",
            "as_of": "2026-09-25", "valuation_date": T0.isoformat(),
            "output_identity": "conditional_scenario", "case": case,
            "value_unit": "USD billion", "share_unit": "billion shares",
            "per_share_unit": "USD/share", "assumption_ids": ["A-V-R26", "A-V-STUB",
                "A-V-FCFF", "A-V-BRIDGE", "A-V-NO-CHANGE", "D-V-SHARES",
                "A-V-INCREMENT"] + [event["assumption_id"] for event in (av, dh) if event],
            "cash_flows": cash_flows, "terminal_pv_bn": terminal,
            "operating_ev_bn": ev, "terminal_fraction": terminal / ev,
            "capital_components_bn": components, "capital_bridge_bn": bridge,
            "shares_bn": shares, "av_net_pv_bn": av_value, "dh_net_pv_bn": dh_value,
            "av_ledger": av, "dh_ledger": dh,
            "equity_bn": ev + bridge + av_value + dh_value,
            "per_share_usd": (ev + bridge + av_value + dh_value) / shares,
            "required_increment_bn": required, "wacc": w, "terminal_growth": g,
            "missing": ["2026E_actual_FCFF", "2026-09-24_actual_dilution_and_capital",
                        "defensible_parameter_bounds", "AV_and_DH_net_recovery"]}


def share_event_ledger(shares_bn, equity_bn, sbc_expense_bn, grant_shares_bn,
                       buyback_cash_bn, buyback_shares_bn):
    """Illustrative future grant (already in EBIT) and paid buyback, not a cap-table forecast."""
    _amounts(**locals())
    if (min(shares_bn, equity_bn, sbc_expense_bn, grant_shares_bn,
            buyback_cash_bn, buyback_shares_bn) < 0 or shares_bn <= buyback_shares_bn
            or bool(buyback_cash_bn) != bool(buyback_shares_bn)):
        raise ValueError("future buyback needs paired cash and shares; shares remain positive")
    return {"unit": "USD billion / billion shares", "policy": "SBC-in-EBIT/no-addback",
            "forecast_grant_expense_already_in_ebit_bn": sbc_expense_bn,
            "future_grant_shares_for_future_cap_table_bn": grant_shares_bn,
            "extra_sbc_equity_deduction_bn": 0, "future_grant_extra_shares_bn": 0,
            "buyback_cash_out_bn": buyback_cash_bn,
            "after_buyback_equity_bn": equity_bn - buyback_cash_bn,
            "after_buyback_shares_bn": shares_bn - buyback_shares_bn,
            "missing_reason": "Future grant vesting, proceeds, tax and actual buyback dates unknown"}


def evaluate_v(base, prudent, bounds=None, capital_dilution=None):
    """RGV-v1 gate; supplied evidence/bounds must be independently audited before use."""
    if (not isinstance(base, dict) or not isinstance(prudent, dict)
            or (base.get("case"), prudent.get("case")) != ("base", "prudent")
            or any(r.get("scenario_version") != "P4-v1/V-input-v3" or
                   r.get("output_identity") != "conditional_scenario" or
                   r.get("valuation_date") != T0.isoformat() for r in (base, prudent))):
        raise ValueError("matching P4 base and prudent conditional scenarios required")
    for r in (base, prudent):
        if r.get("value_unit") != "USD billion" or r.get("share_unit") != "billion shares" or r.get("per_share_unit") != "USD/share":
            raise ValueError("inconsistent V units")
        _amounts(equity=r.get("equity_bn"), shares=r.get("shares_bn"),
                 ev=r.get("operating_ev_bn"), bridge=r.get("capital_bridge_bn"),
                 av=r.get("av_net_pv_bn"), dh=r.get("dh_net_pv_bn"))
        if (r["shares_bn"] <= 0 or abs(r["equity_bn"] - (r["operating_ev_bn"] +
                r["capital_bridge_bn"] + r["av_net_pv_bn"] + r["dh_net_pv_bn"])) > 1e-9
                or abs(r["per_share_usd"] - r["equity_bn"] / r["shares_bn"]) > 1e-9):
            raise ValueError("conditional equity/share bridge does not reconcile")
    b, p = base["per_share_usd"], prudent["per_share_usd"]
    _amounts(base_per_share=b, prudent_per_share=p)
    conditional = ("BOTH_MEET_CONDITIONALLY" if b >= 76.142 and p >= 69.22 else
                   "CONDITIONALLY_FRAGILE" if b >= 76.142 or p >= 69.22 else "BOTH_BELOW")
    missing = []
    if bounds is None:
        missing.append("defensible_bounds")
    else:
        if (not isinstance(bounds, dict) or bounds.get("as_of") != T0.isoformat()
                or bounds.get("unit") != "USD/share"
                or not isinstance(bounds.get("evidence_id"), str)
                or not bounds["evidence_id"].strip()):
            raise ValueError("dated sourced USD/share bounds required")
        lows = (bounds.get("base_lower_usd"), bounds.get("prudent_lower_usd"))
        upper = bounds.get("global_upper_usd")
        _amounts(base_lower=lows[0], prudent_lower=lows[1], global_upper=upper)
        if min(*lows, upper) < 0 or lows[0] > b or lows[1] > p or max(b, p) > upper:
            raise ValueError("bounds contradict the supplied scenarios")
    if capital_dilution is None:
        missing.append("dated_capital_and_dilution_bridge")
    else:
        if (not isinstance(capital_dilution, dict)
                or capital_dilution.get("as_of") != T0.isoformat()
                or capital_dilution.get("unit") != "USD billion / billion shares"
                or any(not isinstance(capital_dilution.get(key), str) or
                       not capital_dilution[key].strip() for key in
                       ("source_id", "dilution_source_id"))):
            raise ValueError("dated sourced capital/dilution bridge required")
        for key, value in (("shares_bn", base["shares_bn"]),
                           ("base_bridge_bn", base["capital_bridge_bn"]),
                           ("prudent_bridge_bn", prudent["capital_bridge_bn"])):
            _amounts(**{key: capital_dilution.get(key)})
            if abs(capital_dilution[key] - value) > 1e-9:
                raise ValueError("capital/dilution does not reconcile with scenario")
    status = "UNDETERMINED"
    if not missing:
        if lows[0] >= 76.142 and lows[1] >= 69.22:
            status = "PASS"
        elif upper < 69.22:
            status = "FAIL"
    return {"track": "V", "rule_version": "RGV-v1", "as_of": "2026-09-25",
            "valuation_date": T0.isoformat(), "status": status,
            "output_identity": "formal_rgv_verdict" if status != "UNDETERMINED" else "undetermined",
            "conditional_result": conditional, "base_per_share_usd": b,
            "prudent_per_share_usd": p, "base_line_usd": 76.142,
            "prudent_line_usd": 69.22, "missing": missing,
            "evidence_ids": ([bounds["evidence_id"]] if bounds is not None else []) +
                            ([capital_dilution["source_id"], capital_dilution["dilution_source_id"]]
                             if capital_dilution is not None else []),
            "qualification": "Bounds and source identities require independent evidence audit; metadata alone is not proof"}


DERIVED = ROOT / "data/derived/2026-09-25"
PRICE = 69.22  # PRICE-0924 close; INV compares against the same frozen reference price
HURDLE = .10  # J-INV-H, author-approved 2026-09-26
MARGINS_OF_SAFETY = {"none": .10, "yellow": .20}  # J-INV-MOS, author-approved 2026-09-26
YEARS = range(2027, 2032)


def _rows(name):
    with (DERIVED / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def _segments():
    return {(r["source_id"], r["column"], r["segment"], r["metric"], r["definition"]):
            float(r["value"]) for r in _rows("segment-history.csv")}


def _path(value):
    path = tuple(value) if isinstance(value, (tuple, list)) else (value,) * 5
    if len(path) != 5:
        raise ValueError("five annual values (2027-2031) required")
    _amounts(**{f"y{i}": v for i, v in enumerate(path)})
    return path


def dcf_equity(start, growth, margin, tax, da, capex, nwc, stub_ebit, stub_tax, rate,
               terminal, bridge, shares, av_outflow=0):
    """USD bn DCF on P4 dates: 98-day stub, 2027-2031 year-end flows, perpetuity at 2031.

    start is the base-year driver (revenue for P4, Gross Bookings for INV); margin, D&A
    and CapEx are ratios to it. av_outflow is extra AV cash outside FCFF (2027-2031 only).
    """
    growth, margin, tax, da, capex, av_outflow = map(_path, (growth, margin, tax, da, capex,
                                                             av_outflow))
    _amounts(start=start, nwc=nwc, stub_ebit=stub_ebit, stub_tax=stub_tax, rate=rate,
             terminal=terminal, bridge=bridge, shares=shares)
    if start <= 0 or shares <= 0 or rate <= terminal:
        raise ValueError("positive base and shares, and rate above terminal growth, required")
    stub = (stub_ebit * (1 - stub_tax) + start * (da[0] - capex[0])) * 98 / 365
    ev = stub * (1 + rate) ** (-98 / 365)
    av_pv, level, flows = 0, start, []
    for i, year in enumerate(YEARS):
        before, level = level, level * (1 + growth[i])
        flow = (level * margin[i] * (1 - tax[i]) + level * (da[i] - capex[i])
                - (level - before) * nwc)
        discount = (1 + rate) ** (-(date(year, 12, 31) - T0).days / 365)
        ev += flow * discount
        av_pv += av_outflow[i] * discount
        flows.append({"year": year, "base_bn": level, "ebit_bn": level * margin[i],
                      "fcff_bn": flow, "discount_factor": discount})
    terminal_pv = flow * (1 + terminal) / (rate - terminal) * discount
    ev += terminal_pv
    equity = ev + bridge - av_pv
    return {"stub_fcff_bn": stub, "flows": flows, "terminal_pv_bn": terminal_pv,
            "operating_ev_bn": ev, "terminal_fraction": terminal_pv / ev,
            "av_outflow_pv_bn": av_pv, "equity_bn": equity, "per_share_usd": equity / shares}


def p4_inputs(case, **changes):
    """V-input-v3 expressed for dcf_equity (revenue base); changes override single inputs."""
    a, r = SCENARIOS[case], valuation_scenario(case)
    return dict(start=55.227, growth=a["growth"], margin=a["margin"], tax=a["tax"], da=.014,
                capex=a["capex"], nwc=a["nwc"], stub_ebit=6.7, stub_tax=a["tax"],
                rate=a["wacc"], terminal=a["terminal"], bridge=r["capital_bridge_bn"],
                shares=r["shares_bn"]) | changes


def solve(fn, target, low, high):
    """Bisection for a monotone fn(x) == target on [low, high]; raises when not bracketed."""
    _amounts(target=target, low=low, high=high)
    f_low = fn(low) - target
    if f_low * (fn(high) - target) > 0:
        raise ValueError("target not bracketed: no solution in range")
    for _ in range(100):
        mid = (low + high) / 2
        f_mid = fn(mid) - target
        if (f_mid > 0) == (f_low > 0):
            low, f_low = mid, f_mid
        else:
            high = mid
    return (low + high) / 2


def implied_rate(inputs, price=PRICE):
    """Annual return implied by paying `price` for these cash flows; not a forecast."""
    return solve(lambda w: dcf_equity(**(inputs | {"rate": w}))["per_share_usd"], price,
                 inputs["terminal"] + 1e-6, 1.0)


def breakeven_c_weight(value_a, value_b, value_c, price, a_share, margin):
    """Largest weight on C keeping the weighted value >= price x (1 + margin).

    a_share splits the non-C weight between A and B. None: unreachable even at zero C.
    """
    _amounts(value_a=value_a, value_b=value_b, value_c=value_c, price=price,
             a_share=a_share, margin=margin)
    if not 0 <= a_share <= 1 or price <= 0 or margin < 0:
        raise ValueError("a_share in [0,1], positive price and nonnegative margin required")
    target = price * (1 + margin)
    rest = a_share * value_a + (1 - a_share) * value_b
    if rest < target:
        return None
    return 1.0 if value_c >= target else (rest - target) / (rest - value_c)


def inv_base():
    """2026E drivers (A-INV-BASE26): 2026H1 same-definition segment margins on GB.

    GB level = 2026H1 actual + Q3 guidance midpoint + Q4 frozen G path (USD bn). The
    corporate/other ratio is the H1 gap between segment profit and GAAP EBIT, so the
    driver tree reconciles to reported GAAP operating income by construction.
    """
    seg, h, path = _segments(), history(), forecast_g()
    h1 = ("IR-Q1-26", "IR-Q2-26")

    def total(segment, metric, definition="reported"):
        return sum(seg[s, "current", segment, metric, definition] for s in h1)
    gb = {s: total(s, "gross_bookings") for s in ("Mobility", "Delivery", "Freight")}
    gb_h1 = sum(gb.values())
    profit = {s: total(s, "segment_profit", "segment_operating_income") for s in gb}
    ebit_h1 = h["2026Q1", "gaap_operating_income"] + h["2026Q2", "gaap_operating_income"]
    corporate = -total("Corporate", "segment_profit", "segment_operating_income") / gb_h1
    other = (total("Group", "segment_profit_table_total", "segment_operating_income")
             - ebit_h1) / gb_h1
    return {"gb_2026e_bn": (gb_h1 + path[0] + path[1]) / 1000,
            "gb_2026h1_bn": gb_h1 / 1000,
            "segment_share": {s: gb[s] / gb_h1 for s in gb},
            "segment_margin": {s: profit[s] / gb[s] for s in gb},
            "corporate": corporate, "other_reconciling": other,
            "corporate_and_other": corporate + other, "ebit_margin": ebit_h1 / gb_h1,
            "assumption_ids": ["A-INV-BASE26", "D-G-Q3-MID", "A-G-SCALE"]}


def inv_exposure():
    """A-INV-US-SHARE: US share of Mobility GB proxied by US&CAN revenue with/without Freight."""
    d = {r["disclosure_id"]: float(r["value"]) for r in _rows("disclosures.csv")}
    seg = _segments()
    freight = sum(seg[s, "current", "Freight", "revenue", "reported"]
                  for s in ("IR-Q1-25", "IR-Q2-25"))
    us, total = d["D-USCAN-REV-2025H1"], d["D-TOTAL-REV-2025H1"]
    low, high = (us - freight) / (total - freight), us / total
    share = round((low + high) / 2, 2)
    return {"us_share_ex_freight": low, "us_share_with_freight": high, "us_share": share,
            "top20_share": d["D-TOP20-GB-FY25"] / 100,
            "exposed_share": share * d["D-TOP20-GB-FY25"] / 100}


INV_COMMON = {  # INV-v1 common assumptions, author-approved and frozen 2026-09-26
    "delivery_growth": (.18, .15, .13, .11, .09), "freight_growth": .05,
    "delivery_margin_step": .002, "corporate_step": -.0005, "mobility_margin_shift": 0,
    "tax": (.15, .15, .15, .19, .23), "stub_tax": .09, "da": .0035,
    "capex": (.0015, .0015, .0015, .0015, .0035), "nwc": 0}
INV_SCENARIOS = {  # INV-v1 A/B/C, frozen 2026-09-26; C growth derives from exposure x capture
    "A": {"mobility_growth": (.20, .18, .16, .14, .12), "mobility_margin_step": .0025,
          "av_outflow": 0, "terminal": .025},
    "B": {"mobility_growth": (.17, .15, .13, .11, .09), "mobility_margin_step": .001,
          "av_outflow": 1.1, "terminal": .025},
    "C": {"mobility_growth": (.17, .15, .13, .11, .09), "mobility_margin_step": -.003,
          "av_outflow": 2.2, "terminal": .015, "capture": .50},
}


def inv_inputs(name, **changes):
    """dcf_equity inputs for INV scenario A/B/C on a Gross Bookings base (USD bn)."""
    p = INV_COMMON | INV_SCENARIOS[name] | changes
    base = inv_base()
    start = p.get("base_gb_bn", base["gb_2026e_bn"])
    mobility = _path(p["mobility_growth"])
    if "capture" in p:
        loss = inv_exposure()["exposed_share"] * p["capture"]
        mobility = tuple((1 + g) * (1 - loss) ** .2 - 1 for g in mobility)
    growth = {"Mobility": mobility, "Delivery": _path(p["delivery_growth"]),
              "Freight": _path(p["freight_growth"])}
    da, capex = _path(p["da"]), _path(p["capex"])
    if capex[-1] < da[-1]:
        raise ValueError("terminal year needs CapEx >= D&A")
    level = {s: start * base["segment_share"][s] for s in growth}
    m0 = base["segment_margin"]
    gb, ebit, mobility_margin = [], [], []
    for k in range(1, 6):
        margin = {"Mobility": m0["Mobility"] + p["mobility_margin_shift"]
                  + p["mobility_margin_step"] * k,
                  "Delivery": m0["Delivery"] + p["delivery_margin_step"] * k,
                  "Freight": m0["Freight"] * (1 - k / 5)}
        level = {s: level[s] * (1 + growth[s][k - 1]) for s in level}
        gb.append(sum(level.values()))
        ebit.append(sum(level[s] * margin[s] for s in level)
                    - gb[-1] * (base["corporate_and_other"] + p["corporate_step"] * k))
        mobility_margin.append(margin["Mobility"])
    valuation_base = valuation_scenario("base")
    inputs = dict(start=start, growth=[gb[0] / start - 1] + [b / a - 1 for a, b in zip(gb, gb[1:])],
                  margin=[e / g for e, g in zip(ebit, gb)], tax=p["tax"], da=da, capex=capex,
                  nwc=p["nwc"], stub_ebit=start * base["ebit_margin"], stub_tax=p["stub_tax"],
                  rate=HURDLE, terminal=p["terminal"],
                  bridge=valuation_base["capital_bridge_bn"],
                  shares=valuation_base["shares_bn"], av_outflow=p["av_outflow"])
    return inputs, {"mobility_growth": mobility, "mobility_margin": mobility_margin, "gb_bn": gb}


def inv_scenario(name, rate=HURDLE, **changes):
    """Conditional per-share value of INV-v1 scenario A/B/C at one hurdle rate."""
    inputs, paths = inv_inputs(name, **changes)
    return dcf_equity(**(inputs | {"rate": rate})) | paths | {
        "scenario": name, "rule_version": "INV-v1", "as_of": "2026-09-25",
        "output_identity": "conditional_scenario", "rate": rate,
        "ebit_margin_on_gb": inputs["margin"], "unit": "USD billion / USD per share"}


def investment_judgment(price=PRICE, weights=None, mechanisms=None):
    """INV-v1 stance; without author weights, reports break-even weights on C only."""
    _amounts(price=price)
    mechanisms = ew_status()["mechanisms"] if mechanisms is None else mechanisms
    values = {n: inv_scenario(n)["per_share_usd"] for n in INV_SCENARIOS}
    rates = {n: implied_rate(inv_inputs(n)[0], price) for n in INV_SCENARIOS}
    core = [mechanisms[m] for m in ("M1", "M2", "M3")]
    margin = MARGINS_OF_SAFETY["yellow" if "YELLOW" in core else "none"]
    thesis_break = "RED" in core and price > values["C"]
    breakeven = {share: {"worth_if_c_at_most": breakeven_c_weight(
                             values["A"], values["B"], values["C"], price, share, margin),
                         "avoid_if_c_above": breakeven_c_weight(
                             values["A"], values["B"], values["C"], price, share, 0)}
                 for share in (0, .25, .5)}
    expected = None
    if weights is not None:
        _amounts(**{f"w_{k}": v for k, v in weights.items()})
        if set(weights) != set(values) or min(weights.values()) < 0 or \
                abs(sum(weights.values()) - 1) > 1e-9:
            raise ValueError("weights for A, B, C must be nonnegative and sum to 1")
        expected = sum(weights[n] * values[n] for n in values)
    if thesis_break or (expected is not None and expected < price):
        stance = "AVOID"
    elif expected is None:
        stance = "DEPENDS_ON_WEIGHTS"
    else:
        stance = "WORTH_CONDITIONAL" if expected >= price * (1 + margin) else "WATCH"
    return {"track": "INV", "rule_version": "INV-v1", "as_of": "2026-09-25", "price": price,
            "output_identity": "conditional_judgment", "stance": stance,
            "values": values, "implied_rates": rates, "margin_of_safety": margin,
            "thesis_break": thesis_break, "mechanisms": mechanisms,
            "expected_value": expected, "breakeven": breakeven,
            "qualification": "Research framework, not personal investment advice"}


EW_THRESHOLDS = {  # EW-v1 (yellow, red), author-approved and frozen 2026-09-26
    "EW-01": (13, 8),      # Mobility GB cc YoY %: yellow < 13; red < 8 two quarters
    "EW-02": (0, -.3),     # Mobility margin YoY pp: yellow <= 0; red <= -0.3 two quarters
    "EW-03": (-1, -1),     # adjusted take rate YoY pp: yellow < -1; red two quarters and EW-02 < 0
    "EW-05": (0, 0),       # frequency YoY %: yellow <= 0; red < 0 two quarters and MAPCs < 10%
    "EW-05_mapcs": 10,
    "EW-06": (.8, 1.2),    # TTM CapEx / revenue %: yellow > 0.8; red > 1.2 two quarters
    "EW-07": 80,           # TTM FCF / Adjusted EBITDA %: yellow < 80 (red: TTM FCF falls twice)
    "EW-08": (10, 15)}     # AV cities live on Uber at 2026Q4: yellow < 10; upside >= 15
EW_MECHANISMS = {"M1": ("EW-01", "EW-09", "EW-10"), "M2": ("EW-02", "EW-03"),
                 "M3": ("EW-06", "EW-07"), "M4": ("EW-05",), "M5": ("EW-01",)}
G_LINE_GROWTH = 95 * 59250 / 49740 - 100  # frozen G line as nominal YoY growth, percent


def _ew_status(values, yellow, red):
    """Per-quarter status; red needs two consecutive quarters, missing is never green."""
    out = []
    for i, x in enumerate(values):
        previous = values[i - 1] if i else None
        if x is None:
            out.append("UNKNOWN")
        elif red(x) and previous is not None and red(previous):
            out.append("RED")
        else:
            out.append("YELLOW" if yellow(x) else "GREEN")
    return out


def ew_series():
    """EW-v1 quarterly indicators from same-release columns (percent or pp); None = n/a."""
    seg, h = _segments(), history()
    bmc = {r["period"]: float(r["value"]) for r in _rows("disclosures.csv")
           if r["metric"] == "mobility_revenue_margin_bmc_impact"}
    releases = sorted({(r["release_period"], r["source_id"]) for r in _rows("segment-history.csv")})
    rows = []
    for period, sid in releases:
        def v(segment, metric, column="current", definition="reported"):
            return seg.get((sid, column, segment, metric, definition))
        definition = ("segment_operating_income" if v("Mobility", "segment_profit",
                      definition="segment_operating_income") is not None
                      else "segment_adjusted_ebitda")
        m_gb, m_gb0 = v("Mobility", "gross_bookings"), v("Mobility", "gross_bookings", "prior_year")
        margin = [100 * v("Mobility", "segment_profit", c, definition) / v("Mobility", "gross_bookings", c)
                  for c in ("prior_year", "current")]
        take = [100 * v("Mobility", "revenue", c) / v("Mobility", "gross_bookings", c)
                for c in ("prior_year", "current")]
        # 2024Q3: the prior-year quarter carried an undisclosed business-model impact.
        take_change = None if period == "2024Q3" else take[1] - take[0] + bmc.get(period, 0)
        profits = {s: v(s, "segment_profit", definition=definition) for s in ("Mobility", "Delivery")}
        frequency = [v("Group", "trips", c) / v("Group", "mapcs", c) for c in ("prior_year", "current")]
        rows.append({"period": period, "source_id": sid, "segment_definition": definition,
                     "EW-01": v("Mobility", "gross_bookings_growth_cc"),
                     "EW-01_reported": 100 * (m_gb / m_gb0 - 1),
                     "EW-02": margin[1] - margin[0], "EW-02_margin": margin[1],
                     "EW-03": take_change, "EW-03_reported": take[1] - take[0],
                     "EW-04_gap": 100 * (m_gb / m_gb0 - v("Delivery", "gross_bookings")
                                        / v("Delivery", "gross_bookings", "prior_year")),
                     "EW-04_mobility_profit_share": 100 * profits["Mobility"] / sum(profits.values()),
                     "EW-05": 100 * (frequency[1] / frequency[0] - 1),
                     "EW-05_mapcs": 100 * (v("Group", "mapcs") / v("Group", "mapcs", "prior_year") - 1),
                     "group_gb_growth_cc": v("Group", "gross_bookings_growth_cc")})
    # Prior-year columns extend FCF/EBITDA back to 2023Q3; overlaps are checked equal in
    # verify_readiness, so either column can supply a quarter.
    quarterly = {(r["period"], r["metric"]): float(r["value"]) for r in _rows("segment-history.csv")
                 if r["segment"] == "Group" and r["metric"] in ("free_cash_flow", "adjusted_ebitda")}
    order = sorted({q for q, _ in quarterly})
    for row in rows:
        i = order.index(row["period"])
        window, prior = order[i - 3:i + 1], order[i - 7:i - 3] if i >= 7 else []
        known = all((p, "revenue") in h for p in window) and len(window) == 4
        row["EW-06"] = (100 * sum(h[p, "operating_cash_flow"] - h[p, "fcf_company"] for p in window)
                        / sum(h[p, "revenue"] for p in window) if known else None)
        ttm = sum(quarterly[p, "free_cash_flow"] for p in window) if len(window) == 4 else None
        row["EW-07"] = (100 * ttm / sum(quarterly[p, "adjusted_ebitda"] for p in window)
                        if ttm is not None else None)
        row["EW-07_ttm_fcf_growth"] = (100 * (ttm / sum(quarterly[p, "free_cash_flow"] for p in prior) - 1)
                                       if ttm is not None and len(prior) == 4 else None)
    return rows


def ew_status(events=None):
    """EW-v1 statuses as of the frozen package; events may append post-baseline rows."""
    rows, t = ew_series(), EW_THRESHOLDS
    series = {k: [r[k] for r in rows] for k in ("EW-01", "EW-02", "EW-03", "EW-05", "EW-06", "EW-07")}
    status = {
        "EW-01": _ew_status(series["EW-01"], lambda x: x < t["EW-01"][0], lambda x: x < t["EW-01"][1]),
        "EW-02": _ew_status(series["EW-02"], lambda x: x <= t["EW-02"][0], lambda x: x <= t["EW-02"][1]),
        "EW-06": _ew_status(series["EW-06"], lambda x: x > t["EW-06"][0], lambda x: x > t["EW-06"][1])}
    ew02 = series["EW-02"]
    status["EW-03"] = ["RED" if s == "RED" and ew02[i] < 0 else "YELLOW" if s == "RED" else s
                       for i, s in enumerate(_ew_status(series["EW-03"], lambda x: x < t["EW-03"][0],
                                                        lambda x: x < t["EW-03"][1]))]
    mapcs = [r["EW-05_mapcs"] for r in rows]
    status["EW-05"] = ["RED" if s == "RED" and mapcs[i] < t["EW-05_mapcs"] else "YELLOW" if s == "RED" else s
                       for i, s in enumerate(_ew_status(series["EW-05"], lambda x: x <= t["EW-05"][0],
                                                        lambda x: x < t["EW-05"][1]))]
    fcf = [r["EW-07_ttm_fcf_growth"] for r in rows]
    status["EW-07"] = []
    for i, (x, f) in enumerate(zip(series["EW-07"], fcf)):
        falling = i > 0 and None not in (f, fcf[i - 1]) and f < 0 and fcf[i - 1] < 0
        status["EW-07"].append("RED" if falling and rows[i]["group_gb_growth_cc"] > 0 else
                               "UNKNOWN" if x is None else "YELLOW" if x < t["EW-07"] else "GREEN")
    disclosure = {r["disclosure_id"]: r for r in _rows("disclosures.csv")}
    share = float(disclosure["D-AV-SHARE-2026Q2"]["value"])
    events = _rows("av-channel-events.csv") + list(events or [])
    uber_live = {(e["city"], e["operator"]) for e in events if e["event_type"] == "baseline"
                 and e["channel"] == "uber" and e["status"] == "live"}
    new = [e for e in events if e["event_type"] != "baseline"]
    if any(e["event_type"] not in ("own_app_launch", "uber_exit", "uber_launch") for e in new):
        raise ValueError("unknown channel event type")
    latest = {k: v[-1] for k, v in status.items()} | {
        "EW-09": "GREEN" if share > 0 else "RED",
        "EW-10": ("RED" if any(e["event_type"] == "uber_exit" for e in new) else
                  "YELLOW" if any(e["event_type"] == "own_app_launch"
                                  and (e["city"], e["operator"]) in uber_live for e in new)
                  else "GREEN"),
        "EW-08": "PENDING"}
    mechanisms = {}
    for m, ids in EW_MECHANISMS.items():
        now = [latest[i] for i in ids]
        before = [status[i][-2] for i in ids if i in status]
        two_yellow = now.count("YELLOW") >= 2 and before.count("YELLOW") >= 2
        mechanisms[m] = ("RED" if "RED" in now or two_yellow else
                         "YELLOW" if "YELLOW" in now else "GREEN")
    waymo = [e for e in events if e["operator"] == "Waymo" and e["event_type"] == "baseline"]
    cpuc = [float(r["value"]) for r in disclosure.values()
            if r["metric"] == "waymo_ca_driverless_trips"]
    return {"track": "EW", "rule_version": "EW-v1", "as_of": "2026-09-25",
            "latest_period": rows[-1]["period"], "output_identity": "warning_status",
            "indicators": latest, "history": status, "mechanisms": mechanisms,
            "m6_masking": (rows[-1]["group_gb_growth_cc"] >= G_LINE_GROWTH and
                           bool({latest["EW-01"], latest["EW-02"]} & {"YELLOW", "RED"})),
            "u1": {"av_cities_live": [float(disclosure[k]["value"]) for k in
                                      ("D-AV-CITIES-2025Q4", "D-AV-CITIES-2026Q2")],
                   "av_cities_target_2026": float(disclosure["D-AV-CITIES-TARGET-2026"]["value"]),
                   "uber_launch_events": sum(e["event_type"] == "uber_launch" for e in new)},
            "ew11_context": {
                "waymo_own_app_cities": sum(e["channel"] == "own_app" for e in waymo),
                "waymo_uber_cities": sum(e["channel"] == "uber" for e in waymo),
                "waymo_up_next": sum(e["status"] == "planned" for e in waymo),
                "waymo_ca_trips_2026q2": sum(cpuc)},
            "gaps": [k for k, v in latest.items() if v in ("UNKNOWN", "PENDING")]}


if __name__ == "__main__":
    for case in SCENARIOS:
        print(case, valuation(case))
    for name, args in {
        "downside": (100, 6, 2, 4, .75, 2000, 100000),
        "central": (175, 8, 3, 4, .5, 1000, 0),
        "upside": (350, 10, 4, 4, .25, 800, 0),
    }.items():
        print(name, city(*args))
