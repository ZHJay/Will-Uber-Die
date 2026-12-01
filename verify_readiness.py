"""Check the frozen source/quarter tables, without treating them as a model."""

import csv
import copy
import hashlib
import html
import re
import subprocess
import sys
import zipfile
from decimal import Decimal
from datetime import date
from pathlib import Path

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parent
FROZEN = ROOT / "data/frozen/2026-09-25"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def records(name):
    with (FROZEN / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def validate_cutoff(sources):
    for source in sources:
        if source["as_of_2026_09_25"] == "yes":
            check(not source["publication_date"] or source["publication_date"] <= "2026-09-25", source["source_id"] + " post-cutoff")


def validate_dictionary(path, audit=False):
    expected = {11: "TripStartDate", 20: "TripAcceptDate", 21: "TripPickupDate", 22: "TripDropoffDate", 23: "VMTP1", 24: "VMTP2", 25: "VMTP3", 28: "PickUpTract"}
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        sheet = workbook["Trip-Level Data Dictionary"]
        for row, label in expected.items():
            observed, definition = sheet[f"A{row}"].value, sheet[f"G{row}"].value
            check(observed == label, f"dictionary A{row} label: expected {label}, got {observed}")
            check(isinstance(definition, str) and definition.strip(), f"dictionary G{row} definition missing")
            if audit:
                print("CPUC DICTIONARY", f"{sheet.title}!A{row}", observed, f"G{row}", definition)
        return expected
    finally:
        workbook.close()


def validate_rows(sources, history):
    """Reject unsupported row references before reading binary evidence."""
    by_source = {r["source_id"]: r for r in sources}
    by_id = {r["record_id"]: r for r in history}
    check(len(by_source) == len(sources) and len(by_id) == len(history), "duplicate ID")
    expected_metrics = {"mapcs", "trips", "gross_bookings", "revenue", "gaap_operating_income", "operating_cash_flow", "fcf_company", "capex"}
    for row in history:
        rid, metric, period = row["record_id"], row["metric"], row["period"]
        check(metric in expected_metrics and row["entity"] == "Uber group", rid + " metric/scope")
        check(rid == ("C-" if row["status"] == "derived_candidate" else "G-") + period + "-" + metric, rid + " record identity")
        unit = "million monthly consumers" if metric == "mapcs" else "million consumer trips" if metric == "trips" else "USD million"
        check(row["original_unit"] == row["normalized_unit"] == unit, rid + " unit")
        check(row["currency"] == ("USD" if unit == "USD million" else ""), rid + " currency")
        check(row["missing_reason"] == "" and row["locator"], rid + " missing/provenance")
        check(int(row["original_value"]) == int(row["normalized_value"]), rid + " normalized value")
        source_ids = row["source_id"].split("+")
        check(all(s in by_source and by_source[s]["as_of_2026_09_25"] == "yes" and by_source[s]["local_path"] for s in source_ids), rid + " unsupported source")
        if row["status"] == "actual":
            check(re.fullmatch(r"202[0-9]Q[1-4]", period) is not None and row["period_type"] == "quarter" and not row["derivation"], rid + " guidance/non-quarter actual")
            check(metric != "capex" and len(source_ids) == 1, rid + " actual kind")
            check(re.fullmatch(r"IR-Q[1-4]-[0-9]{2}", source_ids[0]) is not None, rid + " actual source kind")
            # Every current actual is explicitly cited from that release's current-period column.
            check(source_ids[0] == f"IR-Q{period[-1]}-{period[2:4]}" and row["locator"] == f"p2 Financial and Operational Highlights / {metric}", rid + " source/column mismatch")
        elif row["status"] == "derived":
            check(metric == "capex" and row["period_type"] == "quarter" and rid == f"G-{period}-capex", rid + " derivation type")
            inputs = [f"G-{period}-operating_cash_flow", f"G-{period}-fcf_company"]
            check(row["derivation"] == " - ".join(inputs) and all(x in by_id for x in inputs), rid + " derivation expression")
            check(source_ids == [by_id[inputs[0]]["source_id"]] == [by_id[inputs[1]]["source_id"]], rid + " derived source")
            check(int(row["original_value"]) == int(by_id[inputs[0]]["original_value"]) - int(by_id[inputs[1]]["original_value"]), rid + " arithmetic")
        else:
            check(row["status"] == "derived_candidate" and row["period_type"] == "trailing_12_months" and metric != "mapcs", rid + " nonadditive/guidance TTM")
            check(re.fullmatch(r"TTM-202[0-9]Q[1-4]", period) is not None, rid + " TTM period")
            end = period[4:]
            check(end in {"2025Q2", "2026Q2"}, rid + " unregistered TTM")
            quarters = ["2024Q3", "2024Q4", "2025Q1", "2025Q2"] if end == "2025Q2" else ["2025Q3", "2025Q4", "2026Q1", "2026Q2"]
            inputs = [f"G-{q}-{metric}" for q in quarters]
            check(row["derivation"] == " + ".join(inputs) and all(x in by_id for x in inputs), rid + " TTM expression")
            check(source_ids == [by_id[x]["source_id"] for x in inputs], rid + " TTM sources")
            check(int(row["original_value"]) == sum(int(by_id[x]["original_value"]) for x in inputs), rid + " TTM arithmetic")


DERIVED = ROOT / "data/derived/2026-09-25"


def derived(name):
    with (DERIVED / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def flat(text):
    return " ".join(text.split())


def html_text(path):
    return flat(html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", path.read_text(encoding="utf-8", errors="ignore"), flags=re.S))))


def validate_segments(sources, history, rows):
    """P7 same-release cells: table identities, cross-file equality, then each PDF row."""
    by_source = {s["source_id"]: s for s in sources}
    value = {(r["source_id"], r["column"], r["segment"], r["metric"], r["definition"]): int(r["value"]) for r in rows}
    check(len(rows) == 346 and len(value) == len(rows) == len({r["record_id"] for r in rows}), "segment rows/duplicates")
    for (sid, column, segment, metric, definition), total in value.items():
        if metric.endswith("_table_total"):
            base = metric[:-len("_table_total")]
            parts = ["Mobility", "Delivery", "Freight"] + (["Corporate"] if base == "segment_profit" else [])
            check(sum(value[sid, column, p, base, definition] for p in parts) == total, f"{sid} {column} {metric} {definition} sum")
            group = (base, "reported") if base != "segment_profit" else ("adjusted_ebitda", "reported") if definition == "segment_adjusted_ebitda" else None
            check(group is None or value[sid, column, "Group", *group] == total, f"{sid} {column} {metric} group total")
    actual = {(r["period"], r["metric"]): int(r["original_value"]) for r in history if r["status"] == "actual"}
    alias = {"free_cash_flow": "fcf_company"}
    current = {(r["period"], r["segment"], r["metric"], r["definition"]): int(r["value"]) for r in rows if r["column"] == "current"}
    for r in rows:
        key = (r["period"], alias.get(r["metric"], r["metric"]))
        if r["segment"] == "Group" and r["column"] == "current" and key in actual:
            check(int(r["value"]) == actual[key], r["record_id"] + " differs from group history")
        overlap = (r["period"], r["segment"], r["metric"], r["definition"])
        check(r["column"] == "current" or overlap not in current or current[overlap] == int(r["value"]), r["record_id"] + " restated")
    lines = {}
    for r in rows:
        source = by_source[r["source_id"]]
        check(source["as_of_2026_09_25"] == "yes" and source["publication_date"] <= "2026-09-25", r["record_id"] + " source")
        if r["source_id"] not in lines:
            text = subprocess.check_output(["pdftotext", "-layout", "-f", "2", "-l", "4", str(FROZEN / source["local_path"]), "-"], text=True)
            lines[r["source_id"]] = [(page, line.strip()) for page, chunk in enumerate(text.split("\f"), 2) for line in chunk.splitlines()]
        found = lines[r["source_id"]]
        header, label = r["locator"].split(" / ")[:2]
        start = 0 if header == "Financial and Operational Highlights" else next(i for i, (_, line) in enumerate(found) if line == header + ":")
        page, line = next((p, line) for p, line in found[start:] if line.startswith(label))
        rest = re.sub(r"^ ?\(\d\)(?:, ?\(\d\))*", "", line[len(label):])
        cells = [0 if t == "—" else -int(t[1:-1].replace(",", "")) if t.startswith("(") else int(t.replace(",", "")) for t in re.findall(r"\(?[\d,]*\d\)?|—", rest)]
        cell = cells[3] if r["metric"] == "gross_bookings_growth_cc" else cells[0 if r["column"] == "prior_year" else 1]
        check(page == int(r["page"]) and cell == int(r["value"]), r["record_id"] + " PDF mismatch")


def validate_disclosures(sources, rows):
    """Company statements used by P6/P7: every quoted snippet must sit on the cited page."""
    by_source = {s["source_id"]: s for s in sources}
    check(len(rows) == 24 and len({r["disclosure_id"] for r in rows}) == 24, "disclosure rows")
    for r in rows:
        source = by_source[r["source_id"]]
        path = FROZEN / source["local_path"]
        check(source["as_of_2026_09_25"] == "yes" and (source["publication_date"] or "") <= "2026-09-25", r["disclosure_id"] + " source")
        if path.suffix == ".pdf":
            text = flat(subprocess.check_output(["pdftotext", "-layout", "-f", r["page"], "-l", r["page"], str(path), "-"], text=True))
        elif path.suffix == ".html":
            text = html_text(path)
            check(f"{int(float(r['value'])):,}" in r["quote"], r["disclosure_id"] + " value not in quote")
        else:
            with zipfile.ZipFile(path) as archive:
                member = next(n for n in archive.namelist() if n.endswith("AV_Month_Part0-Deployment.csv"))
                monthly = {f"{row['Year']}-{int(row['Month']):02d}": row["TotalTrips"] for row in csv.DictReader(archive.read(member).decode("utf-8-sig").splitlines())}
            text = monthly[r["period"]]
            check(int(text.replace(",", "")) == int(float(r["value"])), r["disclosure_id"] + " value")
        for snippet in r["quote"].split("|"):
            check(snippet in text, r["disclosure_id"] + " quote missing: " + snippet)


def validate_events(sources, rows):
    """Baseline AV channel rows must match the frozen Waymo page and the Uber city slide."""
    by_source = {s["source_id"]: s for s in sources}
    check(len(rows) == 47 and all(r["event_type"] == "baseline" for r in rows), "channel baseline rows")
    rides = html_text(FROZEN / by_source["WAYMO-RIDES-LIVE"]["local_path"])
    serving, up_next = rides.split("Serving Riders In", 1)[1].split("Up Next", 1)
    slide = flat(subprocess.check_output(["pdftotext", "-layout", "-f", "10", "-l", "10", str(FROZEN / by_source["IR-Q4-25-SUPP"]["local_path"]), "-"], text=True))
    for r in rows:
        city = r["city"]
        if r["source_id"] == "WAYMO-RIDES-LIVE":
            on_uber = re.search(re.escape(city) + r", [A-Z]{2} Ride on Uber", serving) is not None
            check((r["status"] == "planned" and city in up_next[:400]) or (r["status"] == "live" and city in serving and on_uber == (r["channel"] == "uber")), r["event_id"] + " Waymo page")
        else:
            check(r["source_id"] == "IR-Q4-25-SUPP" and city.replace("San Francisco ", "") in slide, r["event_id"] + " Uber slide")
    check(sum(r["source_id"] == "IR-Q4-25-SUPP" and r["status"] == "live" for r in rows) == 7, "Uber live AV city count")


def main():
    sources = records("sources.csv")
    history = records("group-history.csv")
    check(len(sources) == 37 and len(history) == 78, "row counts")
    check(len({r["source_id"] for r in sources}) == len(sources), "duplicate source ID")
    check(len({r["record_id"] for r in history}) == len(history), "duplicate history ID")
    by_source = {r["source_id"]: r for r in sources}
    by_id = {r["record_id"]: r for r in history}
    # Dates, issued principal and expected proceeds must be paired; this does not invent t0 cash.
    check("2,042,560,121" in (FROZEN / "raw/wud-v-sec-q2-26.html").read_text(), "July cover shares")
    prospectus = (FROZEN / "raw/wud-v-euro-prospectus.html").read_text()
    issue = (FROZEN / "raw/wud-v-euro-issue.html").read_text()
    check("&euro;4,453 million" in prospectus and "4,500,000,000" in prospectus, "bond prospectus")
    check("September 15, 2026" in issue and "750,000,000" in issue, "bond completion")
    ecb = records("raw/wud-v-ecb-eurusd.csv")
    check(len(ecb) == 1 and ecb[0]["TIME_PERIOD"] == "2026-09-24" and ecb[0]["OBS_VALUE"] == "1.1367", "EURUSD reference")
    fx = Decimal(ecb[0]["OBS_VALUE"])
    check((Decimal("4.453") - Decimal("4.5")) * fx == Decimal("-0.0534249"), "issue proceeds minus debt")
    t0 = date(2026, 9, 24)
    days = [(date(y, 12, 31) - t0).days for y in range(2026, 2032)]
    check(days == [98, 463, 829, 1194, 1559, 1924], "valuation dates")
    stub = [(Decimal("6.700") * (1 - tax) + Decimal("55.227") * (Decimal(".014") - capex)) * Decimal(98) / Decimal(365)
            for tax, capex in [(Decimal(".24"), Decimal(".008")), (Decimal(".26"), Decimal(".012"))]]
    check([round(x, 3) for x in stub] == [Decimal("1.456"), Decimal("1.361")], "stub arithmetic")
    check({f"E{i}" for i in range(1, 14)} | {"V"} <= {s["parent_e_id"] for s in sources}, "missing E or V source")
    validate_cutoff(sources)
    validate_rows(sources, history)

    for s in sources:
        if not s["local_path"]:
            check(s["status"] == "unverified" and not s["sha256"], s["source_id"])
            continue
        path = FROZEN / s["local_path"]
        check(path.is_file() and str(path.resolve()).startswith(str(FROZEN.resolve()) + "/"), str(path))
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        digest = digest.hexdigest()
        check(digest == s["sha256"], s["source_id"] + " hash mismatch")
        if "--audit" in sys.argv:
            print("SOURCE", s["source_id"], s["sha256"], s["local_path"], s["publication_date"], s["as_of_2026_09_25"])

    values = {r["record_id"]: int(r["original_value"]) for r in history}

    # RGV-v1: source-bound reference arithmetic and synthetic decision boundaries only.
    rule = (ROOT / "docs/pre-model-readiness.zh-CN.md").read_text()
    references = {"gross_bookings": (215622, Decimal("0.10")), "gaap_operating_income": (6700, Decimal("0.20")), "operating_cash_flow": (10424, Decimal("0.25"))}
    for metric, (reference, tolerance) in references.items():
        check(values[f"C-TTM-2026Q2-{metric}"] == reference, metric + " R reference")
        check((Decimal(1) - tolerance) * reference > (Decimal(1) - tolerance - Decimal("0.01")) * reference, metric + " R boundary")
    r = Decimal(59250) / Decimal(values["G-2025Q3-gross_bookings"]) - 1
    check(values["G-2025Q3-gross_bookings"] == 49740 and r > Decimal("0.19") and r < Decimal("0.20"), "G growth assumption")
    for period in ("2025Q4", "2026Q1", "2026Q2"):
        check(Decimal(values[f"G-{period}-gross_bookings"]) * (1 + r) > 0, period + " G path")
    check(Decimal("0.95") / 1 - 1 == Decimal("-0.05") and Decimal("0.94") / 1 - 1 < Decimal("-0.05"), "G strict downside boundary")
    check(all(token in rule for token in ("RGV-v1", "2026Q3—2027Q2", "10%、20%、25%", "59,250/49,740", "连续两季", "v_base ≥ 1.10×P_ref", "v_prudent ≥ P_ref")), "RGV-v1 document contract")
    history_page = (FROZEN / by_source["PRICE-0924"]["local_path"]).read_text()
    price_row = re.search(r"Sep 24, 2026</td>.*?</tr>", history_page)
    check(price_row is not None, "V reference price date missing")
    cells = re.findall(r"<td[^>]*>([0-9,.]+)</td>", price_row.group())
    check(cells[:5] == ["69.45", "70.08", "68.93", "69.22", "69.22"], "V price OHLC or close mismatch")
    if "--audit" in sys.argv:
        print("V PRICE", "2026-09-24", "NYSE UBER USD", "Open High Low Close AdjClose", cells[:5], "source", "PRICE-0924")
    remarks = subprocess.check_output(["pdftotext", "-layout", str(FROZEN / by_source["IR-Q2-26-REMARKS"]["local_path"]), "-"], text=True)
    check("over $10 billion of capital" in remarks and "Delivery Hero" in remarks and "$1.95-2.10 billion" in remarks, "V remarks support missing")
    erp_page = (FROZEN / by_source["DAMODARAN-ERP-SEP"]["local_path"]).read_text()
    check("September 1, 2026" in erp_page and "14% (Trailing 12 month, with adjusted payout)" in erp_page, "V dated ERP evidence missing")
    rates = {row["observation_date"]: row["DGS10"] for row in csv.DictReader((FROZEN / by_source["FRED-DGS10-0923"]["local_path"]).open())}
    check(rates.get("2026-09-23") == "5.11" and "2026-09-24" not in rates, "V rate evidence/cutoff mismatch")
    # V input sensitivity: check the five annual-length FCFF streams, not an as-of-date DCF.
    def scenario(growth, margins, tax, capex, nwc):
        revenue, output = Decimal("55.227"), []
        for rate, margin in zip(growth, margins):
            before = revenue
            revenue *= 1 + Decimal(rate)
            output.append(revenue * Decimal(margin) * (1 - Decimal(tax)) + revenue * Decimal("0.014") - revenue * Decimal(capex) - (revenue - before) * Decimal(nwc))
        return output

    base = scenario([".16", ".14", ".12", ".10", ".08"], [".145", ".16", ".175", ".185", ".19"], ".24", ".008", ".02")
    prudent = scenario([".13", ".11", ".09", ".07", ".05"], [".125", ".135", ".145", ".155", ".16"], ".26", ".012", ".03")
    check([x.quantize(Decimal(".001")) for x in base] == [Decimal(x) for x in ("7.267", "9.140", "11.194", "13.027", "14.471")], "V base FCFF arithmetic")
    check([x.quantize(Decimal(".001")) for x in prudent] == [Decimal(x) for x in ("5.682", "6.853", "8.066", "9.270", "10.092")], "V prudent FCFF arithmetic")
    # Annual FCFF is mapped to year-end 2027-2031 only under the explicit R26 proxy.
    def dated_value(flows, f_stub, w, g, bridge, shares, threshold):
        check(w > g and shares > 0, "invalid DCF denominator")
        pv_stub = f_stub / (Decimal(1) + w) ** (Decimal(days[0]) / Decimal(365))
        pv_annual = sum(f / (Decimal(1) + w) ** (Decimal(d) / Decimal(365)) for f, d in zip(flows, days[1:]))
        terminal = flows[-1] * (1 + g) / (w - g) / (Decimal(1) + w) ** (Decimal(days[-1]) / Decimal(365))
        ev = pv_stub + pv_annual + terminal
        equity = ev + bridge + (Decimal("4.453") - Decimal("4.5")) * fx
        return ev, equity / shares, threshold * shares - equity

    for args, expected in (
        ((base, stub[0], Decimal(".105"), Decimal(".025"), Decimal("-.6426"), Decimal("2.06"), Decimal("76.142")), (Decimal("149.771"), Decimal("72.37"), Decimal("7.78"))),
        ((prudent, stub[1], Decimal(".12"), Decimal(".015"), Decimal("-3.649"), Decimal("2.10"), Decimal("69.22")), (Decimal("82.055"), Decimal("37.31"), Decimal("67.01"))),
    ):
        ev, per_share, gap = dated_value(*args)
        if "--audit" in sys.argv:
            print("V DATED", ev, per_share, gap)
        check((round(ev, 3), round(per_share, 2), round(gap, 2)) == expected, "V dated example arithmetic")
    av_pv = [sum(Decimal(2) / (Decimal(1) + w) ** (Decimal(d) / Decimal(365)) for d in days[1:]) for w in (Decimal(".105"), Decimal(".12"))]
    check([round(x, 2) for x in av_pv] == [Decimal("7.29"), Decimal("6.99")], "AV cash-only stress")
    # Authorized Q2-based proxy: latest disclosed outstanding plus Q2 diluted-basic spread.
    proxy_shares = Decimal("2.042560121") + (Decimal("2.050225") - Decimal("2.036458"))
    check(proxy_shares == Decimal("2.056327121"), "Q2 diluted-share proxy")
    proxy_bridges = [
        (Decimal("5.391") - reserve) + (Decimal("8.759") + Decimal("3.773") + Decimal("1.5")) * (1 - haircut) - Decimal("12.723") - Decimal("1.083")
        for reserve, haircut in [(Decimal("1"), Decimal(".30")), (Decimal("1.5"), Decimal(".50"))]
    ]
    for args, expected in (
        ((base, stub[0], Decimal(".105"), Decimal(".025"), proxy_bridges[0], proxy_shares, Decimal("76.142")), (Decimal("73.01"), Decimal("6.45"))),
        ((prudent, stub[1], Decimal(".12"), Decimal(".015"), proxy_bridges[1], proxy_shares, Decimal("69.22")), (Decimal("38.47"), Decimal("63.24"))),
    ):
        _, per_share, gap = dated_value(*args)
        check((round(per_share, 2), round(gap, 2)) == expected, "Q2-based V proxy")
    check([round((dated_value(*args)[0] + proxy_bridges[i] + (Decimal("4.453") - Decimal("4.5")) * fx - av_pv[i] * Decimal("1.1")) / proxy_shares, 2)
           for i, args in enumerate(((base, stub[0], Decimal(".105"), Decimal(".025"), proxy_bridges[0], proxy_shares, Decimal("76.142")),
                                     (prudent, stub[1], Decimal(".12"), Decimal(".015"), proxy_bridges[1], proxy_shares, Decimal("69.22"))))]
          == [Decimal("69.11"), Decimal("34.73")], "AV cash-only 11bn proxy")
    check(round(((Decimal("314") * (1 - Decimal(".2477")) * Decimal("41.50") / 1000) + Decimal("2.037")) * fx, 3) == Decimal("13.459"), "DH financing-pressure proxy")
    dh_report = subprocess.check_output(["pdftotext", "-layout", str(FROZEN / "raw/wud-v-dh-h1-26.pdf"), "-"], text=True, stderr=subprocess.DEVNULL)
    dh_deck = subprocess.check_output(["pdftotext", "-layout", str(FROZEN / "raw/wud-v-uber-dh-july.pdf"), "-"], text=True)
    check(all(x in dh_report for x in ("2,697.2", "2,771.6", "2,818.9", "1,952.7")), "DH H1 balance and cash scope")
    check(all(x in dh_deck for x in ("$4.2 billion", "lend SSW funds to finance the majority")), "DH acquisition bridge/SSW loan")
    check(Decimal("2.8189") + Decimal(".0311") + Decimal("1.9527") + Decimal(".0059") - Decimal("2.7716") == Decimal("2.0370"), "DH historical narrow net debt")
    if "--audit" in sys.argv:
        print("V SCENARIO FCFF USD bn Y1-Y5", "base", [str(x) for x in base], "prudent", [str(x) for x in prudent], "not dated valuation cash flows")
    financial_headers = set()

    # Verify every actual against its declared source PDF and current-period column.
    for r in history:
        if r["status"] != "actual":
            continue
        s = by_source[r["source_id"]]
        page = subprocess.check_output(["pdftotext", "-layout", "-f", "2", "-l", "2", str(FROZEN / s["local_path"]), "-"], text=True)
        if "--audit" in sys.argv and s["source_id"] not in financial_headers:
            print("PDF HEADER p2", s["source_id"], *[line.strip() for line in page.splitlines()[:5] if line.strip()], sep=" | ")
            financial_headers.add(s["source_id"])
        period = r["period"]
        labels = {"mapcs": "Monthly Active Platform Consumers", "fcf_company": "Free cash flow", "gaap_operating_income": "Income from operations", "operating_cash_flow": "Net cash provided by operating activities", "gross_bookings": "Gross Bookings", "trips": "Trips", "revenue": "Revenue"}
        lines = [line for line in page.splitlines() if re.match(r"^\s*(?:GAAP )?" + re.escape(labels[r["metric"]]) + r"(?:\s*\([^)]*\))?(?:,\s*\([^)]*\))?\s{2,}", line)]
        check(bool(lines), period + " " + r["metric"] + " missing PDF field")
        tail = lines[0].split(labels[r["metric"]], 1)[1]
        tail = re.sub(r"^\s*(?:\([^)]*\)\s*,?\s*)*", "", tail)
        numbers = [int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", tail)]
        check(len(numbers) >= 2 and numbers[1] == values[r["record_id"]], r["record_id"] + " PDF mismatch")
        if "--audit" in sys.argv:
            print("PDF p2", s["source_id"], r["record_id"], "prior/current", numbers[:2], "row", lines[0].strip())

    for period in ("2024Q3", "2024Q4", "2025Q1", "2025Q2", "2025Q3", "2025Q4", "2026Q1", "2026Q2"):
        a = lambda metric: values[f"G-{period}-{metric}"]
        check(a("operating_cash_flow") - a("capex") == a("fcf_company"), period + " FCF")
        source = by_source[by_id[f"G-{period}-capex"]["source_id"]]
        cash = subprocess.check_output(["pdftotext", "-layout", str(FROZEN / source["local_path"]), "-"], text=True)
        cash_page = next((i for i, page in enumerate(cash.split("\f"), 1) if "CONDENSED CONSOLIDATED STATEMENTS OF CASH FLOWS" in page), None)
        check(cash_page is not None, period + " cash statement page")
        cash_section = cash.split("\f")[cash_page - 1]
        if "--audit" in sys.argv:
            heading = cash_section.splitlines()[:8]
            print("CASH HEADER p" + str(cash_page), source["source_id"], *[line.strip() for line in heading if line.strip()], sep=" | ")
        capex_line = next(line for line in cash.splitlines() if line.lstrip().startswith("Purchases of property and equipment"))
        costs = [int(x.replace(",", "")) for x in re.findall(r"\(([0-9,]+)\)", capex_line)]
        check(costs[1] == a("capex"), period + " cash flow capex")
        if "--audit" in sys.argv:
            print("CASH", source["source_id"], period, capex_line.strip())

    with zipfile.ZipFile(FROZEN / "raw/wud-waymo-2026q2.zip") as archive:
        member = next(n for n in archive.namelist() if "AV_Trips_Part0-Deployment-Public.csv" in n)
        with archive.open(member) as stream:
            header = stream.readline().decode().strip().split(",")
            sample = stream.readline().decode().strip().split(",")
        dictionary = validate_dictionary(FROZEN / "raw/wud-cpuc-template.xlsx", "--audit" in sys.argv)
        for row, label in dictionary.items():
            public_label = "PickupTract" if label == "PickUpTract" else label
            check(public_label in header, f"CPUC public column missing for A{row}: {public_label}")
            if "--audit" in sys.argv and public_label != label:
                print("CPUC COLUMN MAPPING", f"dictionary A{row}={label}", "-> public", public_label)
        for field in ("TripStartDate", "TripAcceptDate", "TripPickupDate", "VIN", "VMTP1"):
            check(sample[header.index(field)] == "Redacted", field + " redaction")
        if "--audit" in sys.argv:
            print("CPUC ZIP member", member, "sample row 2", {f: sample[header.index(f)] for f in ("TripStartDate", "TripAcceptDate", "TripPickupDate", "VIN", "VMTP1")})
            print("CPUC PUBLIC HEADERS", {f: header.index(f) + 1 for f in ("TripStartDate", "TripAcceptDate", "TripPickupDate", "VIN", "VMTP1", "PickupTract", "VMTP2", "VMTP3")})
            print("CPUC PUBLIC SAMPLE", {f: sample[header.index(f)] for f in ("PickupTract", "VMTP2", "VMTP3")})

    for doc in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
        content = doc.read_text()
        check(not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", content), str(doc) + " control char")
        for link in re.findall(r"\]\(([^)]+)\)", content):
            if not link.startswith(("https://", "http://", "#")):
                check((doc.parent / link.split("#")[0]).exists(), str(doc) + " broken link " + link)
    print(f"OK: {len(sources)} sources, {len(history)} history rows, PDF/ZIP fields, derivations, links and controls")
    segments, disclosures, events = derived("segment-history.csv"), derived("disclosures.csv"), derived("av-channel-events.csv")
    validate_segments(sources, history, segments)
    validate_disclosures(sources, disclosures)
    validate_events(sources, events)
    print(f"OK: derived {len(segments)} segment cells, {len(disclosures)} disclosures, {len(events)} channel baseline rows")


def negative_checks():
    sources, history = records("sources.csv"), records("group-history.csv")

    cases = (
        ("wrong source", "G-2026Q2-revenue", "source_id", "IR-Q1-25"),
        ("wrong column", "G-2026Q2-revenue", "locator", "p2 Financial and Operational Highlights / revenue; prior period"),
        ("wrong unit", "G-2026Q2-revenue", "original_unit", "USD"),
        ("unsupported evidence", "G-2026Q2-revenue", "source_id", "WAYMO-UBER-LIVE"),
    )
    for name, record_id, key, bad_value in cases:
        changed = copy.deepcopy(history)
        next(r for r in changed if r["record_id"] == record_id)[key] = bad_value
        expected = {"wrong source": "source/column mismatch", "wrong column": "source/column mismatch", "wrong unit": " unit", "unsupported evidence": "unsupported source"}[name]
        try:
            validate_rows(sources, changed)
        except ValueError as exc:
            check(expected in str(exc), name + " rejected for wrong reason: " + str(exc))
            print("REJECTED:", name, "->", exc)
        else:
            raise ValueError("unexpectedly accepted " + name)

    changed = copy.deepcopy(sources)
    next(s for s in changed if s["source_id"] == "IR-Q2-26")["publication_date"] = "2026-09-26"
    try:
        validate_cutoff(changed)
    except ValueError as exc:
        check("post-cutoff" in str(exc), "wrong date-rejection reason: " + str(exc))
        print("REJECTED: post-cutoff ->", exc)
    else:
        raise ValueError("unexpectedly accepted post-cutoff source")

    changed = copy.deepcopy(history)
    guidance = next(r for r in changed if r["record_id"] == "G-2026Q2-revenue")
    guidance.update(record_id="G-2026Q3-revenue", period="2026Q3", locator="p1 Outlook / revenue guidance")
    try:
        validate_rows(sources, changed)
    except ValueError as exc:
        check("source/column mismatch" in str(exc), "wrong guidance-rejection reason: " + str(exc))
        print("REJECTED: guidance as actual ->", exc)
    else:
        raise ValueError("unexpectedly accepted guidance as actual")

    changed = copy.deepcopy(history)
    candidate = next(r for r in changed if r["record_id"] == "C-TTM-2026Q2-trips")
    quarters = ("2025Q3", "2025Q4", "2026Q1", "2026Q2")
    inputs = [next(r for r in changed if r["record_id"] == f"G-{q}-mapcs") for q in quarters]
    candidate.update(record_id="C-TTM-2026Q2-mapcs", metric="mapcs", original_unit="million monthly consumers", normalized_unit="million monthly consumers", currency="", original_value=str(sum(int(r["original_value"]) for r in inputs)), normalized_value=str(sum(int(r["normalized_value"]) for r in inputs)), source_id="+".join(r["source_id"] for r in inputs), derivation=" + ".join(r["record_id"] for r in inputs))
    try:
        validate_rows(sources, changed)
    except ValueError as exc:
        check("nonadditive/guidance TTM" in str(exc), "wrong nonadditive-rejection reason: " + str(exc))
        print("REJECTED: nonadditive MAPCs TTM ->", exc)
    else:
        raise ValueError("unexpectedly accepted nonadditive MAPCs TTM")

    for name, run in (
        ("tampered segment cell", lambda: validate_segments(sources, history, [r | {"value": str(int(r["value"]) + 1)} if r["record_id"] == "S-IR-Q2-26-current-Mobility-gross_bookings-reported" else r for r in derived("segment-history.csv")])),
        ("tampered disclosure quote", lambda: validate_disclosures(sources, [r | {"quote": "AVs are live on Uber in 9 cities"} if r["disclosure_id"] == "D-AV-CITIES-2026Q2" else r for r in derived("disclosures.csv")])),
    ):
        try:
            run()
        except ValueError as exc:
            print("REJECTED:", name, "->", exc)
        else:
            raise ValueError("unexpectedly accepted " + name)

    import tempfile
    workbook = load_workbook(FROZEN / "raw/wud-cpuc-template.xlsx")
    workbook["Trip-Level Data Dictionary"]["A20"] = "IncorrectAcceptDate"
    with tempfile.TemporaryDirectory(prefix="wud-dictionary-test-") as folder:
        tampered = Path(folder) / "dictionary.xlsx"
        workbook.save(tampered)
        workbook.close()
        try:
            validate_dictionary(tampered)
        except ValueError as exc:
            check("dictionary A20 label" in str(exc), "wrong dictionary-rejection reason: " + str(exc))
            print("REJECTED: changed dictionary cell ->", exc)
        else:
            raise ValueError("unexpectedly accepted changed dictionary cell")


if __name__ == "__main__":
    main()
    negative_checks()
