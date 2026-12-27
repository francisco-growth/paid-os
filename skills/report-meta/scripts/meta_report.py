"""report-meta: Meta numbers for the weekly, monthly or custom read, and for audit-meta.

Every number in the report comes from here. Claude only reads the output.
Stdlib only. Reads the client's wiki/context.md section "11. Reporting" (shared:
CRM columns, currency, time zone) and wiki/meta.md "Report settings" (Meta), the
newest meta-ad*.csv in raw/performance/meta (the one Meta export: ad level, by
day; campaign and ad set numbers are built from it), crm-*.csv in raw/crm and
the month's budget sheet budget_YYYY-MM.csv in raw/budget.

The export and the settings are read by analyse-creative's meta_export.py, the one Meta reader.

Conversions: wiki/meta.md "Report settings" names the conversion columns to report (kpis: a, b, c).
Each one is its own event with its own count and its own cost per result, at
every level. Events are never added up and there is no blended CPA.

Usage:
  python -I meta_report.py <client_dir> weekly  [--today YYYY-MM-DD]
  python -I meta_report.py <client_dir> monthly [--today YYYY-MM-DD]
  python -I meta_report.py <client_dir> custom --start YYYY-MM-DD --end YYYY-MM-DD --by campaign|adset|ad|<naming field>[,<another>...]
                                               [--campaign <exact campaign name>]   (one campaign only, plus its CRM rows)
  python -I meta_report.py <client_dir> check   [--today YYYY-MM-DD]   (is the export usable: ad level, no duplicates, no gaps)
  python -I meta_report.py <client_dir> audit   [--start YYYY-MM-DD --end YYYY-MM-DD]   (the counts audit-meta needs)
"""
import argparse
import csv
import datetime as dt
import importlib.util
import os
import re
import sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True  # no cache files next to the scripts it imports


def import_script(skill, name):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", skill, "scripts", name)
    spec = importlib.util.spec_from_file_location(name[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# One Meta reader in paid-os: the export and the settings are read by meta_export.py.
meta = import_script("analyse-creative", "meta_export.py")
KPIS, TARGETS = meta.KPIS, meta.TARGETS  # the same lists, filled by meta.set_kpis
load_settings, set_kpis, newest, num = meta.load_settings, meta.set_kpis, meta.newest, meta.num
load_rows, add_naming = meta.load_rows, meta.add_naming

BASE = ["spend", "impressions", "link_clicks", "lpv"]
MOVED_SPEND = 30  # a line moved when spend changed this much (%) vs the period before
MIN_SHARE = 5  # ...and holds at least this share (%) of the period's spend
MOVED_RESULTS = 50  # ...or an event's results changed this much (%), with min_conversions in one of the periods
PACE_LOW, PACE_HIGH = 90, 110  # pace outside this band (%) is off pace
SPIKE = 150  # a day over this share (%) of the daily target is a spike
MOVED = []  # (dimension, name, why) collected by compare_table, printed at the end
SHARED_NOTE = [False]  # set when a printed line holds more than one event


# ---------- CRM ----------

def crm_source(x, s):
    """'meta' when source / detail is in crm_meta, else the source itself, else 'unknown'."""
    src = (x.get(s["crm_source"]) or "").strip()
    detail = (x.get(s["crm_source_detail"]) or "").strip()
    meta = {m.strip().lower() for m in s["crm_meta"].split(",")}
    if f"{src} / {detail}".lower() in meta or src.lower() in meta:
        return "meta"
    return src or "unknown"


def crm_day(v):
    v = (v or "").strip()[:10]
    try:
        return dt.date.fromisoformat(v)
    except ValueError:
        return None


def load_crm(client_dir, s):
    """CRM lane input: contacts and deals exports. Returns (events, notes, last_day).
    events = list of (kind, date, source, amount); kind = lead | sql | deal."""
    cpath = newest(client_dir, "raw/crm", "crm-contacts*.csv")
    dpath = newest(client_dir, "raw/crm", "crm-deals*.csv")
    notes, events, last = [], [], None
    if not cpath:
        return None, ["no crm-contacts*.csv - CRM lane INCOMPLETE"], None
    with open(cpath, encoding="utf-8-sig") as f:
        r = csv.DictReader(f)
        head, rows = r.fieldnames or [], list(r)
    for col in (s["crm_created"], s["crm_source"], s["crm_sql_date"]):
        if col not in head:
            notes.append(f"contacts file has no '{col}' column - those numbers stay blank")
    for x in rows:
        src = crm_source(x, s)
        d = crm_day(x.get(s["crm_created"]))
        if d:
            events.append(("lead", d, src, 0))
            last = max(last, d) if last else d
        q = crm_day(x.get(s["crm_sql_date"]))
        if q:
            events.append(("sql", q, src, 0))
    notes.append(f"contacts: {os.path.basename(cpath)}, {len(rows)} rows, latest create date {last}")
    if not dpath:
        notes.append("no crm-deals*.csv - pipeline INCOMPLETE")
    else:
        with open(dpath, encoding="utf-8-sig") as f:
            drows = list(csv.DictReader(f))
        for x in drows:
            d = crm_day(x.get(s["crm_created"]))
            if d:
                events.append(("deal", d, crm_source(x, s), num(x.get(s["crm_deal_amount"]))))
        notes.append(f"deals: {os.path.basename(dpath)}, {len(drows)} rows")
    return events, notes, last


def crm_count(events, kind, a, b, src=None, amount=False):
    return sum((e[3] if amount else 1) for e in events
               if e[0] == kind and a <= e[1] <= b and (src is None or e[2] == src))


# ---------- maths ----------

def agg(rows):
    t = {k: 0.0 for k in BASE}
    ev = {k: 0.0 for k in KPIS}
    nulls, evnulls = set(), set()
    for r in rows:
        for k in BASE:
            if r[k] is None:
                nulls.add(k)
            else:
                t[k] += r[k]
        for k in KPIS:
            if r["ev"][k] is None:
                evnulls.add(k)
            else:
                ev[k] += r["ev"][k]
    for k in nulls:
        t[k] = None
    for k in evnulls:
        ev[k] = None
    t["ev"] = ev
    return t


def scaled(t, div):
    """An average period: every total divided by div."""
    out = {k: (t[k] / div if t[k] is not None else None) for k in BASE}
    out["ev"] = {k: (v / div if v is not None else None) for k, v in t["ev"].items()}
    return out


def empty():
    t = {k: None for k in BASE}
    t["ev"] = {k: None for k in KPIS}
    return t


def div(a, b, mult=1):
    return None if a is None or b in (None, 0) else a / b * mult


def ratios(t):
    return {"CPM": div(t["spend"], t["impressions"], 1000), "CTR": div(t["link_clicks"], t["impressions"], 100),
            "CPC": div(t["spend"], t["link_clicks"]), "cost/LPV": div(t["spend"], t["lpv"])}


def cost(t, k):
    """Cost per result for one event: the line's spend divided by that event's count."""
    return div(t["spend"], t["ev"][k])


def events_on(*totals):
    """The events a line recorded in any of the given periods."""
    return [k for k in KPIS if any((t["ev"][k] or 0) > 0 for t in totals)]


def in_range(rows, a, b):
    return [r for r in rows if a <= r["date"] <= b]


def no_row(rows, a, b):
    """Split the days with no row into (missing, idle). Idle: rows exist before and after the day, and no campaign
    has rows on both sides of it, so one had ended and the next had not started. Every other day is missing."""
    have = {r["date"] for r in rows}
    spans = {}
    for r in rows:
        x, y = spans.get(r["campaign"], (r["date"], r["date"]))
        spans[r["campaign"]] = (min(x, r["date"]), max(y, r["date"]))
    missing, idle = [], []
    for i in range((b - a).days + 1):
        d = a + dt.timedelta(i)
        if d in have:
            continue
        inside = have and min(have) < d < max(have)
        (idle if inside and not any(x < d < y for x, y in spans.values()) else missing).append(d)
    return missing, idle


def coverage(rows, a, b):
    return no_row(rows, a, b)[0]


def idle_note(days):
    return (f"{len(days)} days with no row and no campaign running ({', '.join(f'{d:%b %d}' for d in days)}): "
            "read as no delivery, confirm in Ads Manager")


def pct(new, old):
    if new is None or old is None:
        return "-"
    if old == 0:
        return "new" if new else "0%"
    return f"{(new - old) / old * 100:+.0f}%"


def f(v, kind):
    if v is None:
        return "-"
    if kind == "money0":
        return f"{v:,.0f}"
    if kind == "money2":
        return f"{v:,.2f}"
    if kind == "pct":
        return f"{v:.2f}%"
    if kind == "pct0":
        return f"{v:.0f}%"
    if kind == "n1":
        return f"{v:,.1f}"
    return f"{v:,.0f}"


def signal(conv, cpa, base_cpa, target, min_conv):
    """Cost per result vs target, else vs own baseline. A signal, not a call: Claude makes
    the HOLD / FIX / TEST / INVESTIGATE call after the operating check."""
    low = f", low volume ({conv or 0:g})" if (conv or 0) < min_conv else ""
    ref, basis = (target, "target") if target else (base_cpa, "baseline")
    if not conv:
        return "no results"
    if not ref or cpa is None:
        return f"no baseline{low}"
    q = cpa / ref
    out = "cost better" if q <= 0.8 else "cost in line" if q <= 1.2 else "cost worse"
    if base_cpa and cpa >= 2 * base_cpa:
        out = "FLAG cost 2x baseline"
    return f"{out} (vs {basis}){low}"


def moved(dim, name, tc, tp, tb, total, min_conv):
    """Why a line counts as moved, or '' if it did not. Lines under MIN_SHARE of the
    period's spend never move: noise."""
    if not total or (tc["spend"] or 0) / total * 100 < MIN_SHARE:
        return ""
    why = []
    if tp["spend"]:
        ch = (tc["spend"] - tp["spend"]) / tp["spend"] * 100
        if abs(ch) >= MOVED_SPEND:
            why.append(f"spend {ch:+.0f}%")
    elif tc["spend"] and tp["spend"] is not None:
        why.append("new spend")
    for k in KPIS:
        c, b = cost(tc, k), cost(tb, k)
        low = " (low volume)" if (tc["ev"][k] or 0) < min_conv else ""
        if c and b and c >= 2 * b:
            why.append(f"cost per {k} 2x baseline{low}")
        elif c and b and c <= b / 2:
            why.append(f"cost per {k} half its baseline{low}")
        n, p = tc["ev"][k] or 0, tp["ev"][k]
        if p and max(n, p) >= min_conv and abs(n - p) / p * 100 >= MOVED_RESULTS:
            why.append(f"{k} {(n - p) / p * 100:+.0f}%")
    if why:
        MOVED.append((dim, name or "(blank)", ", ".join(why)))
    return ", ".join(why)


# ---------- output ----------

def period_table(label_periods, rows, cur):
    head = f"| Period | Spend {cur} | Impr. | Link clicks | LPV |"
    for k in KPIS:
        head += f" {k} | Cost per {k} |"
    head += " CPM | CTR | CPC | Missing days |"
    print(head)
    print("|" + "---|" * head.count("|", 1))
    shared = False
    for label, a, b in label_periods:
        t = agg(in_range(rows, a, b))
        r = ratios(t)
        mark = "*" if len(events_on(t)) > 1 else ""
        shared = shared or bool(mark)
        miss = coverage(rows, a, b)
        line = (f"| {label} | {f(t['spend'], 'money0')} | {f(t['impressions'], 'n')} | {f(t['link_clicks'], 'n')} | "
                f"{f(t['lpv'], 'n')} |")
        for k in KPIS:
            c = cost(t, k)
            line += f" {f(t['ev'][k], 'n')} | {f(c, 'money0') + (mark if c is not None else '')} |"
        line += (f" {f(r['CPM'], 'money2')} | {f(r['CTR'], 'pct')} | {f(r['CPC'], 'money2')} | "
                 f"{'INCOMPLETE: ' + str(len(miss)) if miss else '0'} |")
        print(line)
    if shared:
        SHARED_NOTE[0] = True


def compare_table(rows, dim, cur_p, prev_p, base_p, s, cur, top=None):
    min_conv = float(s["min_conversions"])
    # a period the file does not fully cover is left blank, never compared
    prev_p = prev_p if prev_p and not coverage(rows, *prev_p) else None
    base_p = base_p if base_p and not coverage(rows, *base_p) else None
    groups = defaultdict(lambda: ([], [], []))
    for r in rows:
        for i, p in enumerate((cur_p, prev_p, base_p)):
            if p and p[0] <= r["date"] <= p[1]:
                groups[r.get(dim, "")][i].append(r)
    items = []
    for name, (c, p, base) in groups.items():
        tc = agg(c)
        tp = agg(p) if prev_p else empty()
        tb = agg(base) if base_p else empty()
        if not tc["spend"] and not tp["spend"]:
            continue  # no delivery in either period
        items.append((tc["spend"] or 0, name, tc, tp, tb))
    items.sort(key=lambda i: (-i[0], i[1]))
    total = sum(i[0] for i in items)
    shown = items[:top] if top else items
    print(f"| {dim} | Spend {cur} | vs prev | Event | Results | vs prev | Cost per result | prev | baseline | CTR | Signal | Moved |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    shared = False
    for _, name, tc, tp, tb in shown:
        evs = events_on(tc, tp)
        mark = "*" if len(evs) > 1 else ""
        shared = shared or bool(mark)
        why = moved(dim, name, tc, tp, tb, total, min_conv) or "-"
        lead = f"| {name or '(blank)'} | {f(tc['spend'], 'money0')} | {pct(tc['spend'], tp['spend'])} |"
        ctr = f(ratios(tc)["CTR"], "pct")
        if not evs:
            print(f"{lead} - | - | - | - | - | - | {ctr} | no results | {why} |")
        same = '"'  # ditto mark: the cell repeats the line above
        cont = f"| {name or '(blank)'} | {same} | {same} |"
        for i, k in enumerate(evs):
            c, p, b = cost(tc, k), cost(tp, k), cost(tb, k)
            print(f"{lead if i == 0 else cont} {k} | {f(tc['ev'][k], 'n')} | "
                  f"{pct(tc['ev'][k], tp['ev'][k])} | {f(c, 'money0') + (mark if c is not None else '')} | "
                  f"{f(p, 'money0')} | {f(b, 'money0')} | {ctr if i == 0 else same} | "
                  f"{signal(tc['ev'][k], c, b, TARGETS.get(k), min_conv)} | {why if i == 0 else same} |")
    if shared:
        SHARED_NOTE[0] = True
    if not prev_p:
        print("\nPrevious period not fully in the file: no comparison, no baseline.")
    if top and len(items) > top:
        print(f"\n{len(items) - top} more not shown (sorted by spend).")


def health_table(rows, cur_p, prev_p, avg_p, cur):
    """Overall: last week, week before, average week of the 4 before that, change vs that average."""
    tl, tp = agg(in_range(rows, *cur_p)), agg(in_range(rows, *prev_p))
    full = not coverage(rows, *avg_p)
    ta = scaled(agg(in_range(rows, *avg_p)), 4) if full else empty()
    rl, rp, ra = ratios(tl), ratios(tp), ratios(ta)
    mark = "*" if len(events_on(tl, tp, ta)) > 1 else ""
    print("| Metric | Last week | Week before | 4-week avg | vs avg |")
    print("|---|---|---|---|---|")

    def line(label, a, b, c, kind, m=""):
        print(f"| {label} | {f(a, kind) + (m if a is not None else '')} | {f(b, kind)} | {f(c, kind)} | {pct(a, c)} |")
    line(f"Spend {cur}", tl["spend"], tp["spend"], ta["spend"], "money0")
    line("Impressions", tl["impressions"], tp["impressions"], ta["impressions"], "n")
    line("Link clicks", tl["link_clicks"], tp["link_clicks"], ta["link_clicks"], "n")
    for k in KPIS:
        line(k, tl["ev"][k], tp["ev"][k], ta["ev"][k], "n1" if (ta["ev"][k] or 0) % 1 else "n")
        line(f"Cost per {k}", cost(tl, k), cost(tp, k), cost(ta, k), "money0", mark)
    for key, kind in (("CPM", "money2"), ("CTR", "pct"), ("CPC", "money2"), ("cost/LPV", "money2")):
        line(key, rl[key], rp[key], ra[key], kind)
    if mark:
        SHARED_NOTE[0] = True
    if not full:
        print(f"\n4-week average not possible: {avg_p[0]} to {avg_p[1]} not fully in the file.")


def change_line(tl, tp, label):
    rl, rp = ratios(tl), ratios(tp)
    parts = [f"spend {pct(tl['spend'], tp['spend'])}"]
    for k in KPIS:
        parts.append(f"{k} {pct(tl['ev'][k], tp['ev'][k])} (cost per {pct(cost(tl, k), cost(tp, k))})")
    parts += [f"{k} {pct(rl[k], rp[k])}" for k in ("CPM", "CTR", "CPC")]
    print(f"\nChange vs {label}: " + ", ".join(parts))


def crm_lane(client_dir, s, camp, cur_p, avg_p, cur, monthly=False):
    """CRM as its own lane, no campaign join. Counted by event date: lead created,
    became SQL, deal created. One bridge: Meta spend per Meta-sourced SQL."""
    weeks = 1 if monthly else 4  # the reference is the month before, or the average of 4 weeks
    this, ref_name, vs = ("Last month", "Month before", "vs before") if monthly else ("Last week", "4-wk avg", "vs avg")
    long_ref = "Month before" if monthly else "4-week average"
    print("\n## CRM lane (no join with Meta; leads by create date, SQLs by date became SQL, pipeline by deal create date)\n")
    events, notes, last = load_crm(client_dir, s)
    for n in notes:
        print(f"- {n}")
    if events is None:
        return
    if last is None or last < cur_p[1]:
        print(f"- INCOMPLETE: CRM file ends {last}, before the end of the {'month' if monthly else 'week'} {cur_p[1]}")
    full = last is not None and min(e[1] for e in events) <= avg_p[0]
    sources = sorted({e[2] for e in events}, key=lambda x: (x != "meta", x == "unknown", x))
    r = f"{ref_name} | {vs}"
    print(f"\n| Source | Leads | {r} | SQLs | {r} | Pipeline {cur} | {r} |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for src in sources + [None]:
        cells = []
        for kind, amt, kd in (("lead", False, "n"), ("sql", False, "n"), ("deal", True, "money0")):
            now = crm_count(events, kind, *cur_p, src, amt)
            avg = crm_count(events, kind, *avg_p, src, amt) / weeks if full else None
            cells += [f(now, kd), f(avg, "n1" if kd == "n" and not monthly else kd), pct(now, avg)]
        print(f"| {src or 'total'} | " + " | ".join(cells) + " |")
    if not full:
        print(f"\n{long_ref} not possible: CRM file does not cover {avg_p[0]} to {avg_p[1]}.")

    # the bridge: Meta's numbers next to the CRM's Meta-sourced numbers
    target = None if s["target_cost_per_sql"] in ("", "unknown") else float(s["target_cost_per_sql"])
    tl = agg(in_range(camp, *cur_p))
    ta = scaled(agg(in_range(camp, *avg_p)), weeks) if full else empty()
    l_now, l_avg = crm_count(events, "lead", *cur_p, "meta"), (crm_count(events, "lead", *avg_p, "meta") / weeks if full else None)
    q_now, q_avg = crm_count(events, "sql", *cur_p, "meta"), (crm_count(events, "sql", *avg_p, "meta") / weeks if full else None)
    cps_now, cps_avg = div(tl["spend"], q_now), div(ta["spend"], q_avg)
    print(f"\n### Meta vs CRM (Meta-sourced in the CRM = {s['crm_meta']})\n")
    print(f"| Metric | {this} | {ref_name} | {vs} |")
    print("|---|---|---|---|")
    lines = [(f"Meta spend {cur}", tl["spend"], ta["spend"], "money0")]
    lines += [(f"Meta: {k} (platform)", tl["ev"][k], ta["ev"][k], "n") for k in KPIS]
    lines += [("Meta-sourced leads (CRM)", l_now, l_avg, "n"), ("Meta-sourced SQLs (CRM)", q_now, q_avg, "n")]
    if len(KPIS) == 1:
        k = KPIS[0]
        lines.append(("CRM leads per Meta conversion", div(l_now, tl["ev"][k], 100), div(l_avg, ta["ev"][k], 100), "pct"))
    lines.append(("Cost per Meta SQL", cps_now, cps_avg, "money0"))
    for label, a, b, kind in lines:
        print(f"| {label} | {f(a, kind)} | {f(b, 'n1' if kind == 'n' and not monthly else kind)} | {pct(a, b)} |")
    if len(KPIS) > 1:
        print("\nPlatform events are listed one by one and never added up. A CRM lead can come from any of them.")
    ref, basis = (target, "target") if target else (cps_avg, ref_name.lower() if monthly else ref_name)
    if cps_now is None:
        sig = f"no Meta SQLs {this.lower()}" if q_now == 0 else "-"
    elif not ref:
        sig = "no reference"
    else:
        q = cps_now / ref
        sig = "FLAG 2x" if q >= 2 else "better" if q <= 0.8 else "in line" if q <= 1.2 else "worse"
        sig = f"cost per Meta SQL {sig} (vs {basis})"
    print(f"\nSignal: {sig}. Target cost per SQL: {s['target_cost_per_sql']}.")
    if monthly:
        print("Spend and SQLs do not line up month to month (an SQL can come from older clicks, and the last month's "
              "newest leads may not be SQLs yet): say how sure you are.")
    else:
        print("Spend and SQLs do not line up week to week (an SQL this week can come from older clicks): lean on the 4-week numbers.")


def event_check(client_dir, s, rows, a, b):
    """The platform count of the demo event against the Meta-sourced demo form leads in the CRM, by day.
    A day with spend, no platform event and CRM leads points at tracking, not at the ads."""
    ev, form = s["crm_demo_event"].strip(), s["crm_demo_form"].strip().lower()
    cpath = newest(client_dir, "raw/crm", "crm-contacts*.csv")
    if not (ev and form and cpath and ev in KPIS):
        return
    with open(cpath, encoding="utf-8-sig") as fh:
        r = csv.DictReader(fh)
        head, crm = r.fieldnames or [], list(r)
    if s["crm_first_conversion"] not in head:
        return
    leads = defaultdict(int)
    for x in crm:
        d = crm_day(x.get(s["crm_created"]))
        if (d and a <= d <= b and (x.get(s["crm_first_conversion"]) or "").strip().lower() == form
                and crm_source(x, s) == "meta"):
            leads[d] += 1
    print(f"\n### Event check by day: {ev} (platform) against {s['crm_demo_form']} leads from Meta (CRM)\n")
    print(f"| Day | Spend | {ev} (platform) | Demo form leads (CRM) | Flag |")
    print("|---|---|---|---|---|")
    quiet, d, tp, tc = 0, a, 0, 0
    while d <= b:
        t = agg(in_range(rows, d, d))
        n, c = t["ev"][ev], leads[d]
        flag = "no platform event" if t["spend"] and not n and c else "-"
        quiet += flag != "-"
        tp, tc = tp + n, tc + c
        print(f"| {d:%a %b %d} | {f(t['spend'], 'money0')} | {f(n, 'n')} | {c} | {flag} |")
        d += dt.timedelta(1)
    print(f"| total | | {f(tp, 'n')} | {tc} | |")
    if quiet >= 3:
        print(f"\nCHECK TRACKING: {quiet} of the last {(b - a).days + 1} days had spend and CRM demo leads but no "
              f"{ev} on the platform. Treat the platform count as in doubt until the event is tested.")
    print("\nThe CRM misses leads that lost their UTM, so the platform count normally runs a little above the CRM count.")


def crm_by_ad(client_dir, s, periods, campaign=None, ad_spend=None, cur=""):
    """CRM leads and SQLs per ad, matched on the ad-level UTM (crm_content = the ad name).
    With crm_demo_form and icp_employees set: the share of demo leads inside the ICP company size."""
    cpath = newest(client_dir, "raw/crm", "crm-contacts*.csv")
    if not cpath:
        return
    with open(cpath, encoding="utf-8-sig") as fh:
        r = csv.DictReader(fh)
        head, rows = r.fieldnames or [], list(r)
    col = s["crm_content"]
    print("\n### CRM leads by ad\n")
    if col not in head:
        print(f"- Not shown: contacts file has no '{col}' column (the ad name as an ad-level UTM). "
              "Set crm_content in section 11.")
        return
    form, band = s["crm_demo_form"].strip().lower(), re.match(r"\s*(\d+)\s*-\s*(\d+)\s*$", s["icp_employees"])
    sized = bool(form and band and s["crm_first_conversion"] in head and s["crm_employees"] in head)
    lo, hi = (int(band.group(1)), int(band.group(2))) if band else (None, None)
    size = f"{lo}-{hi} people" if sized else ""
    mine = [x for x in rows if (x.get(col) or "").strip() and crm_source(x, s) == "meta"
            and (not campaign or (x.get(s["crm_campaign"]) or "").strip() == campaign)]
    low = int(s["min_conversions"])
    for label, a, b in periods:
        t = {}
        for x in mine:
            v = t.setdefault(x[col].strip(), {"leads": 0, "demo": 0, "icp": 0, "sql": 0})
            d, q = crm_day(x.get(s["crm_created"])), crm_day(x.get(s["crm_sql_date"]))
            if d and a <= d <= b:
                v["leads"] += 1
                if sized and (x.get(s["crm_first_conversion"]) or "").strip().lower() == form:
                    v["demo"] += 1
                    e = (x.get(s["crm_employees"]) or "").strip()
                    v["icp"] += 1 if e.isdigit() and lo <= int(e) <= hi else 0
            if q and a <= q <= b:
                v["sql"] += 1
        t = {k: v for k, v in t.items() if v["leads"] or v["sql"]}
        for k, sp in (ad_spend or {}).items():   # an ad that spent and brought no lead still shows
            if sp and k not in t:
                t[k] = {"leads": 0, "demo": 0, "icp": 0, "sql": 0}
        print(f"{label}, {a} to {b}:\n")
        if not t:
            print("- no leads carrying an ad name in this window\n")
            continue
        h = "| Ad | Leads (CRM) |"
        h += f" Demo leads | At {size} | Share at {size} |" if sized else ""
        h += " SQLs |" + (f" Ad spend {cur} | Cost per SQL |" if ad_spend is not None else "")
        print(h)
        print("|" + "---|" * h.count("|", 1))
        tot = {"leads": 0, "demo": 0, "icp": 0, "sql": 0}
        for k in sorted(t, key=lambda k: -t[k]["leads"]) + [None]:
            v = t[k] if k else tot
            if k:
                for m in tot:
                    tot[m] += v[m]
            line = f"| {k or 'total'} | {v['leads']} |"
            if sized:
                share = div(v["icp"], v["demo"], 100)
                note = f" (low volume: {v['demo']})" if share is not None and v["demo"] < low else ""
                line += f" {v['demo']} | {v['icp']} | {'-' if share is None else f'{share:.0f}%'}{note} |"
            line += f" {v['sql']} |"
            if ad_spend is not None:
                sp = ad_spend.get(k) if k else sum(ad_spend.get(n, 0) for n in t)
                line += f" {f(sp, 'money0')} | {f(div(sp, v['sql']), 'money0')} |"
            print(line)
        print()
    if not sized:
        print("Share of demo leads inside the ICP company size not shown: set crm_demo_form (the demo form's name in "
              f"'{s['crm_first_conversion']}') and icp_employees (for example 50-500) in section 11.")
    print("Leads by create date, SQLs by the date they became SQL. A lead that lost its UTM is not here. "
          "A few leads per ad is direction only.")


def crm_campaign(client_dir, s, name, a, b, spend, cur, ad_spend=None):
    """One campaign's CRM rows, matched on the UTM campaign column. Used to close a campaign."""
    col = s["crm_campaign"]
    print(f"\n## CRM rows carrying {col} = {name}, {a} to {b}\n")
    cpath = newest(client_dir, "raw/crm", "crm-contacts*.csv")
    dpath = newest(client_dir, "raw/crm", "crm-deals*.csv")
    if not cpath:
        print("- INCOMPLETE: no crm-contacts*.csv")
        return
    with open(cpath, encoding="utf-8-sig") as fh:
        r = csv.DictReader(fh)
        head, rows = r.fieldnames or [], list(r)
    if col not in head:
        print(f"- INCOMPLETE: contacts file has no '{col}' column. Set crm_campaign in section 11.")
        return

    def inside(x, key):
        d = crm_day(x.get(key))
        return d is not None and a <= d <= b
    mine = [x for x in rows if (x.get(col) or "").strip() == name]
    leads = sum(1 for x in mine if inside(x, s["crm_created"]))
    sqls = sum(1 for x in mine if inside(x, s["crm_sql_date"]))
    created = [d for d in (crm_day(x.get(s["crm_created"])) for x in rows) if d]
    last = max(created) if created else None
    deals, pipe = None, None
    if dpath:
        with open(dpath, encoding="utf-8-sig") as fh:
            drows = [x for x in csv.DictReader(fh)
                     if (x.get(col) or "").strip() == name and inside(x, s["crm_created"])]
        deals, pipe = len(drows), sum(num(x.get(s["crm_deal_amount"])) for x in drows)
    print("| Metric | Value |")
    print("|---|---|")
    print(f"| Campaign spend {cur} | {f(spend, 'money0')} |")
    print(f"| Leads created (CRM) | {leads} |")
    print(f"| SQLs (became SQL in the window) | {sqls} |")
    mark = "*" if SHARED_NOTE[0] else ""
    print(f"| Cost per SQL | {f(div(spend, sqls), 'money0')}{mark} |")
    print(f"| Deals created | {f(deals, 'n')} |")
    print(f"| Pipeline {cur} | {f(pipe, 'money0')} |")
    fc = s["crm_first_conversion"]
    if fc in head:
        forms = {}
        for x in mine:
            k = (x.get(fc) or "").strip() or "(blank)"
            t = forms.setdefault(k, [0, 0])
            t[0] += 1 if inside(x, s["crm_created"]) else 0
            t[1] += 1 if inside(x, s["crm_sql_date"]) else 0
        print(f"\nBy {fc}:\n")
        print("| Form | Leads created (CRM) | SQLs |")
        print("|---|---|---|")
        for k in sorted(forms, key=lambda k: -forms[k][0]):
            print(f"| {k} | {forms[k][0]} | {forms[k][1]} |")
    if mark:
        print("\nCost per SQL marked *: the campaign ran more than one event, so the spend of every ad set is divided "
              "by the SQLs. For one event, divide that ad set's spend (ad set table) by the SQLs of its form above.")
    print(f"\nTarget cost per SQL: {s['target_cost_per_sql']}. CRM file ends {last}"
          f"{' - before the end of the window, INCOMPLETE' if last and last < b else ''}.")
    print("Under-counts: a lead that lost its UTM is not here, and an SQL can arrive weeks after the click. "
          "Re-run after the next CRM pull before quoting it as final.")
    crm_by_ad(client_dir, s, [("Whole window", a, b)], campaign=name, ad_spend=ad_spend, cur=cur)


# ---------- budget pacing ----------

def month_bounds(d):
    a = d.replace(day=1)
    b = (a + dt.timedelta(32)).replace(day=1) - dt.timedelta(1)
    return a, b


def load_budget(client_dir, month):
    """The month's budget sheet. Returns (rows, total, name) or (None, None, name).
    rows = [(campaign, monthly budget)] for Channel = Meta; total = the TOTAL row or None."""
    name = f"budget_{month:%Y-%m}.csv"
    path = os.path.join(client_dir, "raw", "budget", name)
    if not os.path.exists(path):
        return None, None, name
    rows, total = [], None
    with open(path, encoding="utf-8-sig") as fh:
        for x in csv.DictReader(fh):
            if (x.get("Channel") or "").strip().lower() != "meta":
                continue
            camp, bud = (x.get("Campaign") or "").strip(), (x.get("Monthly budget") or "").strip()
            if camp.upper() == "TOTAL":
                total = num(bud) if bud else None
            elif camp:
                rows.append((camp, num(bud) if bud else None))
    return rows, total, name


def spend_by_campaign(rows, a, b):
    out = defaultdict(float)
    for r in in_range(rows, a, b):
        out[r["campaign"]] += r["spend"] or 0
    return out


def pacing(client_dir, camp, asof, cur):
    """Month to date against the budget sheet, as of the last day of data."""
    ms, me = month_bounds(asof)
    gone, total_days, left = asof.day, me.day, me.day - asof.day
    print(f"\n## Budget pacing, {ms:%B %Y}, data as of {asof} (day {gone} of {total_days}, {left} days left)\n")
    rows, sheet_total, name = load_budget(client_dir, ms)
    if rows is None:
        print(f"- INCOMPLETE: no raw/budget/{name}. Pacing needs the month's budget sheet saved as CSV.")
        return
    spent = spend_by_campaign(camp, ms, asof)
    w0 = max(ms, asof - dt.timedelta(6))
    wdays = (asof - w0).days + 1
    last7 = spend_by_campaign(camp, w0, asof)
    budgets = dict(rows)
    names = [c for c, _ in rows] + sorted(c for c in spent if c not in budgets and spent[c])
    print(f"| Campaign | Monthly budget {cur} | Spent to date | Expected to date | Pace | Projected month-end | vs budget | "
          f"Needed per day | Last {wdays} days per day | Flag |")
    print("|---|---|---|---|---|---|---|---|---|---|")

    def brief_dates(c):
        """The start and end of a campaign from its brief, when it has one. A campaign that starts or ends
        inside the month is paced over its own days, not over the whole month."""
        path = os.path.join(client_dir, "projects", "campaigns", c, "brief.md")
        if not os.path.exists(path):
            return None
        with open(path, encoding="utf-8") as fh:
            m = re.search(r'dates:\s*\{\s*start:\s*"(\d{4}-\d\d-\d\d)"\s*,\s*end:\s*"(\d{4}-\d\d-\d\d)"', fh.read())
        if not m:
            return None
        a, b = max(ms, dt.date.fromisoformat(m.group(1))), min(me, dt.date.fromisoformat(m.group(2)))
        return (a, b) if a <= b and (a > ms or b < me) else None

    sums, windows = {"exp": 0.0, "proj": 0.0, "used": False}, []

    def row(label, bud, sp, l7, flag=None, win=None, total=False):
        per_day = l7 / wdays
        if win:
            days = (win[1] - win[0]).days + 1
            done = min(days, max(0, (asof - win[0]).days + 1))
            rest = days - done
            exp = bud * done / days if bud else None
            proj = sp + per_day * rest
            need = (bud - sp) / rest if bud is not None and rest else None
            sums["used"] = True
            windows.append(f"{label} {win[0]:%b %d} to {win[1]:%b %d}")
        else:
            exp = bud * gone / total_days if bud else None
            proj = sp + per_day * left
            need = (bud - sp) / left if bud is not None and left else None
        if total and sums["used"]:
            exp, proj = sums["exp"], sums["proj"]
        elif not total:
            sums["exp"] += exp or 0
            sums["proj"] += proj
        pace = div(sp, exp, 100)
        if flag is None:
            flag = "-" if pace is None else "UNDER PACE" if pace < PACE_LOW else "OVER PACE" if pace > PACE_HIGH else "on pace"
        print(f"| {label} | {f(bud, 'money0')} | {f(sp, 'money0')} | {f(exp, 'money0')} | {f(pace, 'pct0')} | "
              f"{f(proj, 'money0')} | {pct(proj, bud) if bud else '-'} | {f(need, 'money0')} | {f(per_day, 'money0')} | {flag} |")
    for c in names:
        bud, sp = budgets.get(c), spent.get(c, 0.0)
        flag = None
        if c not in budgets:
            flag = "NO BUDGET ROW - live campaign missing from the sheet"
        elif bud is None:
            flag = "budget cell empty"
        elif not sp:
            flag = "BUDGET ROW, NO SPEND"
        elif not last7.get(c) and left and sp <= bud * PACE_HIGH / 100:
            flag = f"stopped (no spend in the last {wdays} days), within budget"
        elif brief_dates(c):
            pass   # paced over its own days
        else:
            # a campaign that started after the 1st is behind the month's straight line by design:
            # judge it on where it lands, not on spend to date
            first = min((r["date"] for r in in_range(camp, ms, asof) if r["campaign"] == c and r["spend"]), default=ms)
            proj = sp + last7.get(c, 0.0) / wdays * left
            if first > ms + dt.timedelta(2) and bud and PACE_LOW <= proj / bud * 100 <= PACE_HIGH:
                flag = f"on pace (started {first:%b %d}, lands within 10% of budget)"
        row(c, bud, sp, last7.get(c, 0.0), flag, brief_dates(c) if c in budgets and bud and sp and flag is None else None)
    row_sum = sum(b for _, b in rows if b)
    row("TOTAL", sheet_total if sheet_total is not None else row_sum, sum(spent.values()), sum(last7.values()), total=True)
    print("\nChecks:")
    if windows:
        print(f"- Paced over the campaign days inside the month, from the brief: {'; '.join(windows)}. "
              "Expected, projected and needed per day use those days, and the TOTAL row adds the campaign rows up.")
    if sheet_total is None:
        print("- Sheet has no TOTAL row: total = the campaign rows added up.")
    else:
        ok = abs(row_sum - sheet_total) < 0.5
        print(f"- Campaign rows add up to the TOTAL row: {'PASS' if ok else 'FAIL'} ({row_sum:,.0f} vs {sheet_total:,.0f})")
    tot_bud = sheet_total if sheet_total is not None else row_sum
    if tot_bud:
        target = tot_bud / total_days
        daily = defaultdict(float)
        for r in in_range(camp, w0, asof):
            daily[r["date"]] += r["spend"] or 0
        spikes = [f"{d} ({v:,.0f})" for d, v in sorted(daily.items()) if v > target * SPIKE / 100]
        print(f"- Days over {SPIKE}% of the daily target ({target:,.0f}) in the last {wdays} days: "
              f"{', '.join(spikes) if spikes else 'none'}")
    print(f"- Pace = spent to date / expected to date; on pace = {PACE_LOW}-{PACE_HIGH}%. Projected month-end = spent to date "
          f"+ the last {wdays} days' average x days left. Needed per day = (budget - spent) / days left.")
    print(f"- Budgets read from raw/budget/{name}. The sheet is never written to.")


def close_month(client_dir, camp, ms, me, cur):
    """Monthly read: the month closed against its budget sheet."""
    print(f"\n## Budget close, {ms:%B %Y}\n")
    rows, sheet_total, name = load_budget(client_dir, ms)
    if rows is None:
        print(f"- INCOMPLETE: no raw/budget/{name}.")
        return
    miss = coverage(camp, ms, me)
    if miss:
        print(f"- INCOMPLETE: {len(miss)} days of {ms:%B} are not in the file. The close below is partial.\n")
    spent = spend_by_campaign(camp, ms, me)
    budgets = dict(rows)
    names = [c for c, _ in rows] + sorted(c for c in spent if c not in budgets and spent[c])
    print(f"| Campaign | Budget {cur} | Spent | Difference | % of budget | Flag |")
    print("|---|---|---|---|---|---|")

    def row(label, bud, sp, flag=None):
        share = div(sp, bud, 100)
        if flag is None:
            flag = "-" if share is None else "UNDER" if share < PACE_LOW else "OVER" if share > PACE_HIGH else "on plan"
        print(f"| {label} | {f(bud, 'money0')} | {f(sp, 'money0')} | {f(sp - bud, 'money0') if bud is not None else '-'} | "
              f"{f(share, 'pct0')} | {flag} |")
    for c in names:
        bud, sp = budgets.get(c), spent.get(c, 0.0)
        flag = "NO BUDGET ROW" if c not in budgets else "budget cell empty" if bud is None else \
            "BUDGET ROW, NO SPEND" if not sp else None
        row(c, bud, sp, flag)
    row_sum = sum(b for _, b in rows if b)
    row("TOTAL", sheet_total if sheet_total is not None else row_sum, sum(spent.values()))
    if sheet_total is not None:
        ok = abs(row_sum - sheet_total) < 0.5
        print(f"\n- Campaign rows add up to the TOTAL row: {'PASS' if ok else 'FAIL'} ({row_sum:,.0f} vs {sheet_total:,.0f})")
    nxt = (me + dt.timedelta(1))
    nrows, _, nname = load_budget(client_dir, nxt)
    print(f"- Next month's sheet raw/budget/{nname}: {'found' if nrows is not None else 'NOT FOUND - type the approved budgets in before the first weekly read'}")
    print(f"- On plan = {PACE_LOW}-{PACE_HIGH}% of budget. Budgets read from raw/budget/{name}.")


def print_moved():
    print("\n## Lines that moved (all levels)\n")
    print(f"Moved = holds {MIN_SHARE}%+ of the period's spend, and spend changed {MOVED_SPEND}%+ vs the period before, "
          f"or new spend, or an event's cost per result 2x or half its baseline, or an event's results changed "
          f"{MOVED_RESULTS}%+ with enough volume.\n")
    if not MOVED:
        print("- none")
    for dim, name, why in MOVED:
        print(f"- {dim}: {name} - {why}")


def shared_note():
    if SHARED_NOTE[0]:
        print("\n## Note on shared spend (*)\n")
        print("A line marked * recorded more than one event (a campaign with ad sets on different events, or the whole "
              "account). Its cost per result divides the whole line's spend by one event, so it reads higher than the "
              "true cost. It is good for week-to-week direction only. The true cost per result is on the lines that "
              "hold one event: an ad set or an ad.")


def header(s, path, rows, missing, notes, today):
    print(f"# Numbers from meta_report.py (run {dt.datetime.now():%Y-%m-%d %H:%M})\n")
    targets = ", ".join(f"{k} {TARGETS[k]:g}" for k in KPIS if k in TARGETS) or "unknown"
    print(f"Conversions reported, each on its own line, never added up: {', '.join(KPIS)} ({s['kpi_label']}). "
          f"Currency {s['currency']}. Time zone {s['timezone']}. Target cost per result: {targets}. "
          f"Low volume under: {s['min_conversions']} results.\n")
    print("## Data coverage")
    yesterday = today - dt.timedelta(1)
    if not path:
        print("- Ad file: no meta-ad*.csv in raw/performance/meta - INCOMPLETE")
    else:
        days = sorted({r["date"] for r in rows})
        gaps = coverage(rows, days[0], days[-1]) if days else []
        fresh = "" if days and days[-1] >= yesterday else f" (latest day is not yesterday {yesterday})"
        print(f"- Ad file (the one Meta export; campaign and ad set numbers are built from it): "
              f"{os.path.basename(path)}, {days[0]} to {days[-1]}{fresh}, {len(rows)} rows"
              f"{', missing days: ' + str(len(gaps)) if gaps else ''}"
              f"{', missing columns: ' + ', '.join(missing) + ' - INCOMPLETE' if missing else ''}")
    idle = no_row(rows, min(r["date"] for r in rows), max(r["date"] for r in rows))[1] if rows else []
    if idle:
        print(f"- Note: {idle_note(idle)}")
    for n in notes:
        print(f"- Note: {n}")
    print()


def file_check(rows):
    """Is the one export usable: ad level, one row per day and ad, no gaps."""
    print("## File check")
    if not rows:
        print("- Result: FAIL (no rows)\n")
        return
    keys = defaultdict(int)
    for r in rows:
        keys[(r["date"], r["campaign"], r["adset"], r["ad"])] += 1
    dup = sum(1 for v in keys.values() if v > 1)
    blank = sum(1 for r in rows if not (r["campaign"] and r["adset"] and r["ad"]))
    days = sorted({r["date"] for r in rows})
    gaps = coverage(rows, days[0], days[-1])
    print(f"- rows with a blank campaign, ad set or ad name: {blank}")
    print(f"- day and ad combinations that appear more than once: {dup}")
    idle = no_row(rows, days[0], days[-1])[1]
    print(f"- days with no row between {days[0]} and {days[-1]}: {len(gaps) + len(idle)}"
          + (f" ({len(gaps)} missing, {len(idle)} with no campaign running)" if idle else ""))
    print(f"- campaigns {len({r['campaign'] for r in rows})}, ad sets {len({(r['campaign'], r['adset']) for r in rows})}, "
          f"ads {len({(r['campaign'], r['adset'], r['ad']) for r in rows})}")
    print(f"- Result: {'PASS' if not (dup or blank) else 'FAIL'}"
          f"{' (days with no row can be days with no delivery: check)' if gaps else ''}\n")


def last_full_week(today):
    end = today - dt.timedelta(today.weekday() + 1)  # last Sunday before today
    return end - dt.timedelta(6), end


# ---------- audit ----------

def audit_table(rows, dim, names, cur, min_conv):
    """One line per campaign, ad set, ad or naming field over the whole window, for audit-meta."""
    creative = import_script("analyse-creative", "analyse_creative.py")
    head = f"| {dim} | Spend {cur} | Impr. | Link clicks | CTR | CPM | CPC | Daily freq | Hook rate | First day | Last day |"
    for k in KPIS:
        head += f" {k} | Cost per {k} |"
    print(head)
    print("|" + "---|" * head.count("|", 1))
    for name, mine in sorted(names.items(), key=lambda i: -sum(r["spend"] or 0 for r in i[1])):
        t = agg(mine)
        if not t["spend"]:
            continue
        r = ratios(t)
        days = [x["date"] for x in mine if x["spend"]]
        mark = "*" if len(events_on(t)) > 1 else ""
        SHARED_NOTE[0] = SHARED_NOTE[0] or bool(mark)
        line = (f"| {name or '(blank)'} | {f(t['spend'], 'money0')} | {f(t['impressions'], 'n')} | "
                f"{f(t['link_clicks'], 'n')} | {f(r['CTR'], 'pct')} | {f(r['CPM'], 'money2')} | {f(r['CPC'], 'money2')} | "
                f"{f(creative.daily_frequency(mine), 'money2')} | {f(creative.funnel(mine)['hook'], 'pct')} | "
                f"{min(days)} | {max(days)} |")
        for k in KPIS:
            n, c = t["ev"][k], cost(t, k)
            low = " (low)" if n and n < min_conv else ""
            line += f" {f(n, 'n')}{low} | {f(c, 'money0') + (mark if c is not None else '')} |"
        print(line)


def audit_read(rows, s, start, end, cur):
    """Everything audit-meta counts, over one window. Fatigue is analyse-creative's rule, on every live ad."""
    creative = import_script("analyse-creative", "analyse_creative.py")
    min_conv = float(s["min_conversions"])
    win = [dict(r, clicks=r["link_clicks"]) for r in in_range(rows, start, end)]  # analyse-creative's name for them
    miss = coverage(win, start, end)
    print(f"## Audit window {start} to {end}{' - INCOMPLETE: ' + str(len(miss)) + ' days have no row' if miss else ''}\n")
    period_table([("total", start, end)], rows, cur)
    dims = ["campaign", "adset", "ad"] + [d for d in ("concept", "format", "style") if any(d in r for r in win)]
    for dim in dims:
        groups = defaultdict(list)
        for r in win:
            # two campaigns can hold an ad set or ad of the same name: keep them apart
            name = f"{r['campaign']} / {r[dim]}" if dim in ("adset", "ad") else r.get(dim, "")
            groups[name].append(r)
        print(f"\n## By {dim}\n")
        audit_table(win, dim, groups, cur, min_conv)

    last28 = max(start, end - dt.timedelta(27))
    weeks = ((end - last28).days + 1) / 7
    print(f"\n## Results per week by ad set, {last28} to {end} (average week)\n")
    print("| campaign | adset | " + " | ".join(f"{k} per week" for k in KPIS) + " |")
    print("|---|---|" + "---|" * len(KPIS))
    sets = defaultdict(list)
    for r in in_range(win, last28, end):
        sets[(r["campaign"], r["adset"])].append(r)
    for (c, a), mine in sorted(sets.items()):
        t = agg(mine)
        if t["spend"]:
            print(f"| {c} | {a} | " + " | ".join(f((t['ev'][k] or 0) / weeks, 'n1') for k in KPIS) + " |")

    print("\n## Concepts that spent 2x the target or more with zero results\n")
    total = agg(win)
    refs = {k: (TARGETS.get(k) or cost(total, k), "target" if TARGETS.get(k) else "account cost per result, no target")
            for k in KPIS}
    refs = {k: v for k, v in refs.items() if v[0]}
    concepts = defaultdict(list)
    for r in win:
        if "concept" in r:
            concepts[r["concept"]].append(r)
    found = []
    for name, mine in sorted(concepts.items()):
        t = agg(mine)
        if refs and not events_on(t) and t["spend"] >= 2 * min(v for v, _ in refs.values()):
            times = ", ".join(f"{t['spend'] / v:.1f}x {k} ({basis})" for k, (v, basis) in refs.items())
            found.append(f"- {name}: {cur} {f(t['spend'], 'money0')} spent, 0 results, {times}")
    print("\n".join(found) if found else
          "- none" if concepts and refs else "- not checked: no concept part in ad_naming, or nothing to compare against")

    print(f"\n## Fatigue, every ad with spend in the last {creative.FATIGUE_DAYS} days to {end}\n")
    print(f"Tired = CTR down {creative.FATIGUE_DROP}% or more (last {creative.FATIGUE_DAYS} days against the "
          f"{creative.FATIGUE_DAYS} before) with frequency over {creative.FATIGUE_FREQ}. Frequency is the average daily one, "
          "which reads lower than the period's.\n")
    print("| campaign | ad | CTR before | CTR now | Change | Daily freq | Tired |")
    print("|---|---|---|---|---|---|---|")
    ads = defaultdict(list)
    for r in win:
        ads[(r["campaign"], r["adset"], r["ad"])].append(r)
    recent = end - dt.timedelta(creative.FATIGUE_DAYS - 1)
    for (c, _, a), mine in sorted(ads.items()):
        if not sum(r["spend"] or 0 for r in in_range(mine, recent, end)):
            continue
        t = creative.fatigue(mine, end)
        state = "TIRED" if t["tired"] else t.get("note", "not checked: no Frequency" if t["freq"] is None else "no")
        change = "-" if t["change"] is None else f"{t['change']:+.0f}%"
        print(f"| {c} | {a} | {f(t['before'], 'pct')} | {f(t['now'], 'pct')} | {change} | {f(t['freq'], 'money2')} | {state} |")

    firsts = {n: min((r["date"] for r in m if r["spend"]), default=None) for n, m in concepts.items()}
    firsts = {n: d for n, d in firsts.items() if d}
    if firsts:
        n = max(firsts, key=firsts.get)
        print(f"\nLast new concept in the window: {n}, first spend {firsts[n]}"
              f"{' (the first day of the window, so it may be older)' if firsts[n] == min(r['date'] for r in win) else ''}.")


# ---------- main ----------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("client_dir")
    ap.add_argument("read", choices=["weekly", "monthly", "custom", "check", "audit"])
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    ap.add_argument("--start", type=dt.date.fromisoformat)
    ap.add_argument("--end", type=dt.date.fromisoformat)
    ap.add_argument("--by", default="campaign", help="custom only: one dimension, or several separated by commas")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--campaign", help="custom only: keep one campaign, by its exact name")
    a = ap.parse_args()

    s, notes = load_settings(a.client_dir)
    set_kpis(s, notes)
    cur = s["currency"]
    path = newest(a.client_dir, "raw/performance/meta", "meta-ad*.csv")
    if newest(a.client_dir, "raw/performance/meta", "meta-campaign*.csv"):
        notes.append("a meta-campaign*.csv is in the folder: it is no longer read, the ad file is the only Meta export")
    rows, missing = load_rows(path, s, notes) if path else ([], [])
    add_naming(rows, s)
    if len(KPIS) > 1:  # an event with no results anywhere in the file is named once, then left out
        idle = [k for k in KPIS if not any((r["ev"][k] or 0) > 0 for r in rows)]
        if idle and len(idle) < len(KPIS):
            notes.append(f"no results in the file for: {', '.join(idle)} - left out of the tables")
            KPIS[:] = [k for k in KPIS if k not in idle]
    header(s, path, rows, missing, notes, a.today)
    mc = float(s["min_conversions"])
    name_dims = []  # naming fields, in order, each once
    for key, skip in (("campaign_naming", ("x", "platform", "objective")), ("adset_naming", ("x", "objective")),
                      ("ad_naming", ("x",))):
        for dim in s[key].split("_"):
            if dim and dim not in skip and dim not in name_dims and len({r.get(dim) for r in rows}) > 1:
                name_dims.append(dim)

    if a.read == "check":
        file_check(rows)

    elif a.read == "audit":
        days = [r["date"] for r in rows if r["date"] < a.today]
        if not days:
            sys.exit("no rows before today in the file")
        file_check(rows)
        audit_read(rows, s, a.start or min(days), a.end or max(days), cur)
        shared_note()

    elif a.read == "weekly":
        ws, we = last_full_week(a.today)
        ps, pe = ws - dt.timedelta(7), we - dt.timedelta(7)
        file_check(rows)
        n = int(s["trend_weeks"])
        bs = ws - dt.timedelta(7 * n)
        avg_p = (ps - dt.timedelta(28), ps - dt.timedelta(1))
        print(f"## Overall: last full week {ws} to {we} vs week before {ps} to {pe}\n")
        health_table(rows, (ws, we), (ps, pe), avg_p, cur)
        tl, tp = agg(in_range(rows, ws, we)), agg(in_range(rows, ps, pe))
        change_line(tl, tp, "week before")
        print(f"\n4-week avg = average week of {avg_p[0]} to {avg_p[1]} (the 4 weeks before the week before).")
        low = [k for k in KPIS if (tl["ev"][k] or 0) < mc or (tp["ev"][k] or 0) < mc]
        if low:
            print(f"\nLOW VOLUME: under {mc:g} results in one of the two weeks for {', '.join(low)}. "
                  f"Read cost per result with its count, next to CPM, CTR, cost/LPV.")
        print(f"\n## Weekly trend, last {n} full weeks (Mon-Sun)\n")
        weeks = [(f"wk {we - dt.timedelta(7 * i + 6)}", we - dt.timedelta(7 * i + 6), we - dt.timedelta(7 * i))
                 for i in range(n - 1, -1, -1)]
        period_table(weeks, rows, cur)
        base = (bs, ps - dt.timedelta(1))
        print(f"\nBaseline for calls = {base[0]} to {base[1]} (the weeks before the week before).\n")
        print("## By campaign, last week vs week before\n")
        compare_table(rows, "campaign", (ws, we), (ps, pe), base, s, cur)
        print("\n## By ad set\n")
        compare_table(rows, "adset", (ws, we), (ps, pe), base, s, cur)
        for dim in name_dims:
            print(f"\n## By {dim}\n")
            compare_table(rows, dim, (ws, we), (ps, pe), base, s, cur)
        print(f"\n## Top {a.top} ads by spend last week\n")
        compare_table(rows, "ad", (ws, we), (ps, pe), base, s, cur, top=a.top)
        print_moved()
        days = [r["date"] for r in rows if r["date"] < a.today]
        if days:
            pacing(a.client_dir, rows, max(days), cur)
        crm_lane(a.client_dir, s, rows, (ws, we), avg_p, cur)
        event_check(a.client_dir, s, rows, ws, we)
        crm_by_ad(a.client_dir, s, [("Last week", ws, we), ("Last 4 weeks", ws - dt.timedelta(21), we)])
        shared_note()

    elif a.read == "monthly":
        n = int(s["trend_months"])
        ms, me = month_bounds(a.today.replace(day=1) - dt.timedelta(1))
        months = []
        d = ms
        for _ in range(n):
            months.insert(0, month_bounds(d))
            d = d.replace(day=1) - dt.timedelta(1)
        ps, pe = months[-2] if n > 1 else month_bounds(ms - dt.timedelta(1))
        print(f"## Last full month {ms:%B %Y} vs {ps:%B %Y}\n")
        period_table([(f"{x:%b %Y}", x, y) for x, y in months], rows, cur)
        change_line(agg(in_range(rows, ms, me)), agg(in_range(rows, ps, pe)), "month before")
        base = (months[0][0], ps - dt.timedelta(1)) if n > 2 else (ps, pe)
        print("\n## By campaign, last month vs month before\n")
        compare_table(rows, "campaign", (ms, me), (ps, pe), base, s, cur)
        print("\n## By ad set, last month vs month before\n")
        compare_table(rows, "adset", (ms, me), (ps, pe), base, s, cur)
        print(f"\n## Top {a.top} ads by spend last month\n")
        compare_table(rows, "ad", (ms, me), (ps, pe), base, s, cur, top=a.top)
        print_moved()
        close_month(a.client_dir, rows, ms, me, cur)
        crm_lane(a.client_dir, s, rows, (ms, me), (ps, pe), cur, monthly=True)
        crm_by_ad(a.client_dir, s, [("Last month", ms, me)])
        shared_note()

    else:
        if not (a.start and a.end):
            sys.exit("custom needs --start and --end")
        scope = ""
        if a.campaign:
            if not any(r["campaign"] == a.campaign for r in rows):
                sys.exit(f"no campaign named '{a.campaign}' in the file")
            rows = [r for r in rows if r["campaign"] == a.campaign]
            scope = f", campaign {a.campaign} only"
        miss = coverage(rows, a.start, a.end)
        days = (a.end - a.start).days + 1
        prev = (a.start - dt.timedelta(days), a.start - dt.timedelta(1))
        print(f"## {a.start} to {a.end}{scope}"
              f"{' - INCOMPLETE: ' + str(len(miss)) + ' days have no row' if miss else ''}\n")
        period_table([("total", a.start, a.end)], rows, cur)
        for by in [b.strip() for b in a.by.split(",") if b.strip()]:
            print(f"\n## By {by}\n")
            compare_table(rows, by, (a.start, a.end), prev, prev, s, cur, top=a.top)
        print("\n'vs prev' = the same number of days just before. Baseline = that same previous period.")
        if a.campaign:
            win, spend_by_ad = in_range(rows, a.start, a.end), {}
            for x in win:
                spend_by_ad[x["ad"]] = spend_by_ad.get(x["ad"], 0) + x["spend"]
            crm_campaign(a.client_dir, s, a.campaign, a.start, a.end, agg(win)["spend"], cur, spend_by_ad)
        shared_note()


if __name__ == "__main__":
    main()
