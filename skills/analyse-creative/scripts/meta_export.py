"""Reads the Meta ad-level daily export and the client's Meta report settings, for analyse-creative.

Settings: wiki/context.md section "11. Reporting", then wiki/meta.md "Report settings" on top. Stdlib only.
"""
import csv
import datetime as dt
import glob
import os
import re
import sys

DEFAULTS = {
    "kpi": "Results", "kpis": "", "kpi_label": "conversion", "target_cpa": "unknown", "kpi_targets": "",
    "min_conversions": "10", "timezone": "unknown", "currency": "EUR",
    "campaign_naming": "", "adset_naming": "", "ad_naming": "",
    "trend_weeks": "8", "trend_months": "3",
    "crm_created": "Create Date", "crm_source": "Original Traffic Source",
    "crm_source_detail": "Original Traffic Source Drill-Down 1",
    "crm_sql_date": "Became a Sales Qualified Lead Date", "crm_deal_amount": "Amount",
    "crm_meta": "Paid Social / Facebook, Paid Social / Instagram",
    "crm_campaign": "utm_campaign", "crm_first_conversion": "First Conversion",
    "crm_content": "utm_content", "crm_employees": "Number of Employees",
    "crm_demo_form": "", "crm_demo_event": "", "icp_employees": "",
    "target_cost_per_sql": "unknown",
}
CREATIVE_COLS = {"freq": "Frequency", "v3": "3-second video plays", "thru": "ThruPlays"}  # for the creative read
KPIS = []  # the conversion columns to report, set in main()
TARGETS = {}  # target cost per result, per conversion column


def read_section(path, heading):
    """The '- key: value' lines under a '## <n>. <heading>' section, or None if the file or section is missing."""
    if not os.path.exists(path):
        return None
    text = open(path, encoding="utf-8").read()
    m = re.search(r"^##\s*(?:\d+\.\s*)?" + heading + r"\b[^\n]*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    if not m:
        return None
    return dict(re.findall(r"^-\s*([a-z_]+):\s*(.+?)\s*$", m.group(1), re.M))


def load_settings(client_dir):
    """Shared settings from wiki/context.md section 11 (CRM columns, currency, time zone),
    then the Meta settings from wiki/meta.md 'Report settings' on top. A client with no
    meta.md keeps everything in context.md section 11 (the layout before channel files)."""
    s = dict(DEFAULTS)
    wiki = os.path.join(client_dir, "wiki")
    shared = read_section(os.path.join(wiki, "context.md"), "Reporting")
    meta = read_section(os.path.join(wiki, "meta.md"), "Report settings")
    if shared is None and meta is None:
        return s, ["no '## 11. Reporting' in wiki/context.md and no '## Report settings' in wiki/meta.md - defaults used"]
    s.update(shared or {})
    s.update(meta or {})
    return s, []


def set_kpis(s, notes):
    """kpis: the named conversion columns. Without it, the single kpi column (old behaviour)."""
    KPIS[:] = [k.strip() for k in s["kpis"].split(",") if k.strip()] or [s["kpi"]]
    for part in s["kpi_targets"].split(","):
        if "=" in part:
            k, v = part.rsplit("=", 1)
            try:
                TARGETS[k.strip()] = float(v)
            except ValueError:
                notes.append(f"kpi_targets: '{part.strip()}' is not a number - ignored")
    if len(KPIS) == 1 and s["target_cpa"] not in ("", "unknown"):
        TARGETS.setdefault(KPIS[0], float(s["target_cpa"]))


def newest(client_dir, sub, pattern):
    files = glob.glob(os.path.join(client_dir, *sub.split("/"), pattern))
    return max(files, key=os.path.getmtime) if files else None


def num(v):
    v = (v or "").strip().replace(",", "")
    return float(v) if v else 0.0  # Meta exports a zero as an empty cell


def load_rows(path, s, notes):
    """Return (rows, missing_columns). One row per day x entity."""
    with open(path, encoding="utf-8-sig") as f:
        r = csv.DictReader(f)
        head = r.fieldnames or []
        raw = list(r)
    spend_col = next((c for c in head if c.startswith("Amount spent")), None)
    cols = {"spend": spend_col, "impressions": "Impressions", "link_clicks": "Link clicks",
            "lpv": "Landing page views"}
    missing = [k for k, c in cols.items() if c not in head]
    missing_kpis = [k for k in KPIS if k not in head]
    if spend_col and s["currency"] not in spend_col:
        notes.append(f"currency mismatch: export says '{spend_col}', the client's wiki says {s['currency']}")
    if "Reporting starts" in head and not ("Ad name" in head and "Ad set name" in head and "Campaign name" in head):
        sys.exit(f"{os.path.basename(path)}: not an ad level export - it needs Ad name, Ad set name and Campaign name")
    if "Reporting starts" not in head:
        sys.exit(f"{os.path.basename(path)}: no 'Reporting starts' column - not a Meta Ads Manager export")
    rows, not_daily, indicators = [], 0, set()
    for x in raw:
        if x.get("Reporting starts") != x.get("Reporting ends"):
            not_daily += 1
            continue
        if x.get("Result indicator"):
            indicators.add(x["Result indicator"])
        row = {"date": dt.date.fromisoformat(x["Reporting starts"]),
               "campaign": x.get("Campaign name", ""), "adset": x.get("Ad set name", ""),
               "ad": x.get("Ad name", "")}
        for k, c in cols.items():
            row[k] = num(x.get(c)) if k not in missing else None
        row["ev"] = {k: (None if k in missing_kpis else num(x.get(k))) for k in KPIS}
        for k, c in CREATIVE_COLS.items():  # blank stays blank (static ads have no video plays)
            row[k] = num(x[c]) if x.get(c) else None
        rows.append(row)
    if not_daily:
        notes.append(f"{os.path.basename(path)}: {not_daily} rows are not daily (summary row or wrong breakdown), skipped")
    if KPIS == ["Results"] and len(indicators) > 1:
        notes.append(f"Results mixes {len(indicators)} events ({', '.join(sorted(indicators))}) - "
                     f"name the conversion columns in section 11 (kpis: a, b, c)")
    return rows, missing + missing_kpis


def add_naming(rows, s):
    for level, key in (("campaign", "campaign_naming"), ("adset", "adset_naming"), ("ad", "ad_naming")):
        parts = [p for p in s[key].split("_")] if s[key] else []
        for row in rows:
            vals = row[level].split("_")
            for i, p in enumerate(parts):
                if p == "x":
                    continue
                row.setdefault(p, vals[i] if len(vals) == len(parts) else "unparsed")
