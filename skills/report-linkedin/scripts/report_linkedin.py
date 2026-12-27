"""report-linkedin: LinkedIn Ads numbers for the weekly, monthly or custom read.

Every number in the report comes from here. Claude only reads the output.
Stdlib only. The LinkedIn export readers and the fatigue rule are audit-linkedin's
(../../audit-linkedin/scripts/audit_linkedin.py), so a custom read over the audit
window gives the audit's numbers. Called by path:

  python -I report_linkedin.py <client_dir> weekly  [--today YYYY-MM-DD]
  python -I report_linkedin.py <client_dir> monthly [--today YYYY-MM-DD]
  python -I report_linkedin.py <client_dir> custom --start YYYY-MM-DD --end YYYY-MM-DD [--campaign <exact name>] [--by adset|ad]
  python -I report_linkedin.py <client_dir> check   [--today YYYY-MM-DD]

A CRM lane, SPLIT weeks and pacing against the budget sheet. Ivan Falco's weekly
checks and penetration rules (references/original-falco in audit-linkedin, MIT +
Commons Clause) and a "who you paid for" demographics section.

Rules built in:
- Every number by campaign (LinkedIn's current names: campaign > ad set > ad).
  No account-wide row, except TOTAL in pacing.
- Each ad set on its own objective: Lead generation -> LinkedIn leads (Lead Gen
  Form), Website conversions -> conversions (Insight Tag). The result of a
  campaign that mixes objectives is marked * (shared spend, direction only).
- The CRM is the judge: leads by create date, SQLs by the date they became SQL,
  pipeline by deal create date. Join: utm_campaign = the LinkedIn campaign name.
- LinkedIn's results against CRM leads: LEAD GAP when LinkedIn counts 20%+ more
  (audit-linkedin T1 bar), SPLIT for a week where the gap is 3+ and one side is
  under half the other.
- A day with no row is missing data, unless one campaign had ended and the next
  had not started.

Reads, from <client_dir>:
  raw/performance/linkedin/linkedin-ad-performance-daily*.csv   (ad by day)
  raw/performance/linkedin/linkedin-adset-reach-30d*.csv, -60d*.csv
  raw/performance/linkedin/linkedin-demographics-<facet>_<start>_<end>.csv
  raw/crm/crm-contacts*.csv, crm-deals*.csv
  raw/budget/budget_YYYY-MM.csv                                 (LinkedIn rows)
  projects/campaigns/<campaign>/brief.md                        (dates, for pacing)
  wiki/linkedin.md "Report settings", wiki/context.md "Reporting"
"""

import argparse
import csv
import datetime as dt
import glob
import importlib.util
import os
import re
import sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")

sys.dont_write_bytecode = True  # no cache files next to the readers it imports


def import_audit():
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "..", "..", "audit-linkedin", "scripts", "audit_linkedin.py")
    spec = importlib.util.spec_from_file_location("audit_linkedin", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


audit = import_audit()
read_export, num, day, load_ads = audit.read_export, audit.num, audit.day, audit.load_ads
fatigue_read, RULE_TEXT, AD_AGE_DAYS, MIN_ADS = audit.fatigue_read, audit.RULE_TEXT, audit.AD_AGE_DAYS, audit.MIN_ADS
PEN_30, PEN_60, PEN_HEALTHY, FREQ_WEEK_MAX = audit.PEN_30, audit.PEN_60, audit.PEN_HEALTHY, audit.FREQ_WEEK_MAX
GAP_BAR = 20.0  # audit-linkedin T1: LinkedIn over the CRM by more than 20% = leads paid for that sales never sees.
SMALL_COUNT = audit.SMALL_COUNT  # under 20 leads on either side a gap is direction only
# report-google's moved rules, LinkedIn signals.
MOVED_SPEND, MIN_SHARE, MOVED_RESULTS, MOVED_CTR = 30, 5, 50, 25
PACE_LOW, PACE_HIGH = 90, 110
SPIKE = 150

SMALL_SIZES = {"1", "2-10", "11-50", "self-employed", "1-10"}
LARGE_SIZES, LOW_SENIORITY, EUROPE = audit.LARGE_SIZES, audit.LOW_SENIORITY, audit.EUROPE
MOVED = []


# ---------- load (export readers from audit-linkedin) ----------

def load_settings(client_dir):
    """audit-linkedin's settings reader, plus the lines only this report needs."""
    s, notes = audit.load_settings(client_dir)
    for k, v in (("currency", "EUR"), ("timezone", "unknown"), ("trend_weeks", "8"), ("trend_months", "3"),
                 ("min_conversions", "10")):
        s.setdefault(k, v)
    m = re.match(r"\s*(\d+)\s*-\s*(\d+)", s.get("icp_employees", ""))
    s["icp"] = (int(m.group(1)), int(m.group(2))) if m else None
    return s, notes


def newest(client_dir, sub, pattern):
    files = glob.glob(os.path.join(client_dir, sub, pattern))
    return max(files, key=os.path.getmtime) if files else None


def file_window(path):
    m = re.search(r"_(\d{4}-\d\d-\d\d)_(\d{4}-\d\d-\d\d)\.csv$", os.path.basename(path))
    return (dt.date.fromisoformat(m.group(1)), dt.date.fromisoformat(m.group(2))) if m else None


def is_web(obj):
    return "website" in obj.lower() or "conversion" in obj.lower()


def load_crm(client_dir, s, camps):
    """CRM events joined on utm_campaign = campaign name: (kind, date, campaign, value)."""
    cpath = newest(client_dir, "raw/crm", "crm-contacts*.csv")
    dpath = newest(client_dir, "raw/crm", "crm-deals*.csv")
    if not cpath:
        return None, None, [], None, None
    src_set = {x.strip().lower() for x in s["crm_linkedin"].split(",")}
    ev, last, nojoin = [], None, []
    with open(cpath, encoding="utf-8-sig") as fh:
        for x in csv.DictReader(fh):
            created = day(x.get(s["crm_created"]))
            if created and (last is None or created > last):
                last = created
            c = (x.get(s["crm_campaign"]) or "").strip()
            if c not in camps:
                src = f"{(x.get(s['crm_source']) or '').strip()} / {(x.get(s['crm_source_detail']) or '').strip()}".lower()
                if src in src_set and created:
                    nojoin.append(created)
                continue
            if created:
                emp_raw = (x.get(s["crm_employees"]) or "").strip()
                size = "unknown"
                if emp_raw and s["icp"]:
                    e = num(emp_raw)
                    size = "icp" if s["icp"][0] <= e <= s["icp"][1] else "small" if e < s["icp"][0] else "large"
                ev.append(("lead", created, c, size))
            for kind, key in (("mql", "crm_mql_date"), ("sql", "crm_sql_date")):
                q = day(x.get(s[key]))
                if q:
                    ev.append((kind, q, c, 0.0))
    if dpath:
        with open(dpath, encoding="utf-8-sig") as fh:
            for x in csv.DictReader(fh):
                c = (x.get(s["crm_campaign"]) or "").strip()
                d = day(x.get(s["crm_created"]))
                if c in camps and d:
                    ev.append(("deal", d, c, num(x.get(s["crm_deal_amount"]))))
    return ev, last, nojoin, cpath, dpath


# ---------- maths ----------

def div(a, b, k=1.0):
    return None if a is None or not b else a / b * k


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


def crm_short(D, end):
    """Print the INCOMPLETE line when the CRM export ends before the window does."""
    if D.crm is not None and D.crm_last and D.crm_last < end:
        print(f"INCOMPLETE: CRM file ends {D.crm_last}, before the end of this window ({end}). CRM counts and "
              "every number built on them are short.\n")


class Data:
    def __init__(self, rows, crm, s, crm_last=None):
        self.rows, self.crm, self.s, self.crm_last = rows, crm, s, crm_last
        self.obj = {}
        for r in rows:
            self.obj.setdefault(r["campaign"], set()).add(r["obj"])
            self.obj.setdefault(("set", r["adset"]), set()).add(r["obj"])
        self.camp_of = {r["adset"]: r["campaign"] for r in rows}
        self.set_of = {r["ad"]: r["adset"] for r in rows}
        self.mc = float(s["min_conversions"]) if s["min_conversions"] not in ("", "unknown") else None

    def kind(self, key):
        objs = self.obj.get(key, set())
        if not objs:
            return "-"
        if all(is_web(o) for o in objs):
            return "web"
        if not any(is_web(o) for o in objs):
            return "lead"
        return "mixed"

    def tot(self, pick, a, b, camps=None):
        """Totals over [a, b] for rows where pick(row); CRM counted on camps (campaign names)."""
        rr = [r for r in in_range(self.rows, a, b) if pick(r)]
        t = defaultdict(float)
        for r in rr:
            for k in ("spend", "impr", "clicks", "lpc", "opens", "leads", "conv"):
                t[k] += r[k]
            t["result"] += r["conv"] if is_web(r["obj"]) else r["leads"]
        t["days"] = len({r["date"] for r in rr})
        if self.crm is not None and camps:
            for kind, d, c, v in self.crm:
                if c in camps and a <= d <= b:
                    if kind == "lead":
                        t["crm_lead"] += 1
                        t["crm_" + v] += 1
                    elif kind == "deal":
                        t["deals"] += 1
                        t["pipe"] += v
                    else:
                        t["crm_" + kind] += 1
        return t


def cost(t, x):
    return div(t["spend"], x) if t["days"] else None


# ---------- format ----------

def f(v, kind="n"):
    if v is None:
        return "-"
    if kind == "money2":
        return f"{v:,.2f}"
    if kind == "money0":
        return f"{v:,.0f}"
    if kind == "pct":
        return f"{v:.1f}%"
    if kind == "pct2":
        return f"{v:.2f}%"
    if kind == "pct0":
        return f"{v:.0f}%"
    if kind == "cnt":
        return f"{v:,.0f}" if abs(v - round(v)) < 1e-9 else f"{v:,.1f}"
    return f"{v:,.0f}"


def chg(new, old):
    if new is None or old is None:
        return "-"
    if old == 0:
        return "new" if new else "0%"
    return f"{(new - old) / old * 100:+.0f}%"


def table(head, rows):
    print("| " + " | ".join(head) + " |")
    print("|" + "---|" * len(head))
    for r in rows:
        print("| " + " | ".join(str(c) for c in r) + " |")
    print()


def by_spend(D, keys, key_of):
    sp = defaultdict(float)
    for r in D.rows:
        sp[key_of(r)] += r["spend"]
    return sorted(keys, key=lambda k: -sp[k])


def result_label(kind):
    return {"lead": "Leads (LinkedIn, Lead Gen Form)", "web": "Conversions (LinkedIn, Insight Tag)",
            "mixed": "Results* (leads + conversions, mixed objectives)"}.get(kind, "Results")


def full_weeks(end, n):
    return [(end - dt.timedelta(7 * i + 6), end - dt.timedelta(7 * i)) for i in range(n - 1, -1, -1)]


# ---------- sections ----------

def header(s, files, rows, notes, today, D):
    print(f"# Numbers from report_linkedin.py (run {dt.datetime.now():%Y-%m-%d %H:%M})\n")
    print(f"Each ad set on its own objective: Lead generation = LinkedIn leads, Website conversions = LinkedIn "
          f"conversions. Currency {s['currency']}. Time zone of the exports UTC (context.md: {s['timezone']}). "
          f"Target cost per SQL {s['target_cost_per_sql']}, target cost per lead {s['target_cpl']}. Results a week "
          f"bar {s['min_results_week']} per ad set (Falco 2.4). Low volume under {s['min_conversions']}. "
          f"icp_employees {s.get('icp_employees')}. No account-wide row.\n")
    print("## Data coverage")
    ds = sorted({r["date"] for r in rows})
    yesterday = today - dt.timedelta(1)
    print(f"- Ad file: {os.path.basename(files['ads'])}, {ds[0]} to {ds[-1]}"
          f"{'' if ds[-1] >= yesterday else f' (latest day is not yesterday {yesterday})'}, {len(rows)} ad-days, "
          f"report rows above the columns: {files['head']}")
    for tag in ("30d", "60d"):
        p = files.get("reach_" + tag)
        w = file_window(p) if p else None
        print(f"- Reach {tag}: {os.path.basename(p) if p else 'MISSING'}"
              f"{'' if not w or w[1] == ds[-1] else f' (ends {w[1]}, the ad file ends {ds[-1]}: penetration is stale)'}")
    dem = files.get("demo") or {}
    wins = sorted({file_window(p) for p in dem.values() if file_window(p)})
    print(f"- Demographics: {len(dem)} facets" + (f", windows {', '.join(f'{a} to {b}' for a, b in wins)}" if wins else ""))
    if D.crm is not None:
        print(f"- CRM: {os.path.basename(files['crm'])}, last contact created {files['crm_last']}"
              f"{', deals file ' + os.path.basename(files['deals']) if files['deals'] else ', no deals file'}")
    else:
        print("- CRM: no crm-contacts*.csv - INCOMPLETE")
    for n in dict.fromkeys(notes):
        print(f"- Note: {n}")
    idle = no_row(rows, ds[0], ds[-1])[1]
    if idle:
        print(f"- Note: {len(idle)} days with no row and no campaign running "
              f"({', '.join(f'{d:%b %d}' for d in idle)}): read as no delivery, confirm in Campaign Manager")
    print()


def file_check(D):
    print("## File check")
    keys = defaultdict(int)
    for r in D.rows:
        keys[(r["date"], r["ad"], r["adset"])] += 1
    dup = sum(1 for v in keys.values() if v > 1)
    ds = sorted({r["date"] for r in D.rows})
    gaps, idle = no_row(D.rows, ds[0], ds[-1])
    print(f"- day and ad combinations that appear more than once: {dup}")
    print(f"- days with no row between {ds[0]} and {ds[-1]}: {len(gaps) + len(idle)}"
          + (f" ({len(gaps)} missing, {len(idle)} with no campaign running)" if idle else ""))
    for a in by_spend(D, {r["adset"] for r in D.rows}, lambda r: r["adset"]):
        ad_days = sorted({r["date"] for r in D.rows if r["adset"] == a})
        print(f"- {D.camp_of[a]} / {a} ({', '.join(sorted(D.obj[('set', a)]))}): {ad_days[0]} to {ad_days[-1]}, "
              f"{len(ad_days)} days")
    print(f"- Result: {'PASS' if not dup and ds else 'FAIL'}\n")


def tracking(D, cur_p, prev_p, nojoin):
    """LinkedIn's results against CRM leads, by campaign: is the count real? prev_p None = no comparison."""
    s = D.s
    print(f"## Tracking: LinkedIn's results against CRM leads, {cur_p[0]} to {cur_p[1]}"
          f"{f' vs {prev_p[0]} to {prev_p[1]}' if prev_p else ''}\n")
    if prev_p is None:
        prev_p = (cur_p[0] - dt.timedelta(1), cur_p[0] - dt.timedelta(1))
    if D.crm is None:
        print("INCOMPLETE: no CRM export - the lead gap is unknown.\n")
        return
    crm_short(D, cur_p[1])
    def gap(t):
        """Gap text: a percentage only when both sides hold SMALL_COUNT+; else direction only."""
        if min(t["result"], t["crm_lead"]) < SMALL_COUNT:
            return "direction only (small counts)"
        return f(div(t["result"] - t["crm_lead"], t["crm_lead"], 100), "pct")

    first, last = min(r["date"] for r in D.rows), max(r["date"] for r in D.rows)
    rows, gaps, small = [], [], []
    for c in by_spend(D, set(D.obj) - {k for k in D.obj if isinstance(k, tuple)}, lambda r: r["campaign"]):
        t = D.tot(lambda r, c=c: r["campaign"] == c, *cur_p, {c})
        p = D.tot(lambda r, c=c: r["campaign"] == c, *prev_p, {c})
        w = D.tot(lambda r, c=c: r["campaign"] == c, first, last, {c})
        if not t["days"] and not p["days"]:
            continue
        gw = div(w["result"] - w["crm_lead"], w["crm_lead"], 100)
        flag = "-"
        if min(w["result"], w["crm_lead"]) < SMALL_COUNT:
            flag = "direction only (whole file under 20 on a side)"
            small.append(c)
        elif gw is not None and gw > GAP_BAR:
            flag = "LEAD GAP (whole file)"
            gaps.append(f"{c} LinkedIn {w['result']:,.0f} against CRM {w['crm_lead']:,.0f} ({f(gw, 'pct')}, {first} to {last})")
        elif w["result"] >= 5 and w["crm_lead"] == 0:
            flag = "LEAD GAP (whole file, CRM 0)"
            gaps.append(f"{c} LinkedIn {w['result']:,.0f} against CRM 0 ({first} to {last})")
        rows.append([c, result_label(D.kind(c)), f"{t['result']:,.0f} / {t['crm_lead']:,.0f}", gap(t),
                     f"{p['result']:,.0f} / {p['crm_lead']:,.0f}", gap(p),
                     f"{w['result']:,.0f} / {w['crm_lead']:,.0f}", gap(w), flag])
    table(["Campaign", "LinkedIn counts", "LinkedIn / CRM, this window", "LinkedIn over CRM",
           "LinkedIn / CRM, before", "Over CRM, before", f"LinkedIn / CRM, whole file ({first} to {last})",
           "Over CRM, whole file (the judge)", "Flag"], rows)
    print(f"Small counts: under {SMALL_COUNT} leads on either side a gap is direction only - read the counts, not a "
          "percentage, never a trend between windows and never a break date. The gap is judged on the whole file.\n")
    if gaps:
        print(f"LEAD GAP (LinkedIn over the CRM by more than {GAP_BAR:.0f}% on the whole file, audit-linkedin T1): "
              f"{'; '.join(gaps)}. Cost per LinkedIn lead flatters the campaign; read cost per CRM lead and cost per SQL.\n")
    elif not small:
        print(f"No lead gap over {GAP_BAR:.0f}% on the whole file.\n")
    if small:
        print(f"Direction only on the whole file (under {SMALL_COUNT} on a side): {', '.join(small)}.\n")
    nj = sum(1 for d in nojoin if cur_p[0] <= d <= cur_p[1])
    print(f"CRM contacts with source {s['crm_linkedin']} whose utm_campaign matches no LinkedIn campaign, same window: {nj}.\n")


def scorecard(D, camps, periods, vs, scale=None, note=""):
    """One table per campaign. periods: [(label, a, b)]; vs: [(i, j, label)]; scale: {i: divisor} for an average."""
    scale = scale or {}
    s, cur, mc = D.s, D.s["currency"], D.mc
    bar = float(s["min_results_week"])
    for c in camps:
        kind = D.kind(c)
        T = []
        for i, (_, a, b) in enumerate(periods):
            t = D.tot(lambda r, c=c: r["campaign"] == c, a, b, {c})
            k = scale.get(i, 1)
            if k != 1:
                for key in list(t):
                    if key != "days":
                        t[key] = t[key] / k
            T.append(t)
        rows = []

        def line(label, get, kind_, low=None):
            cells = []
            for t in T:
                v = get(t)
                cell = f(v, kind_)
                if low and v is not None and mc and low(t) < mc:
                    cell += f" (low volume, {f(low(t), 'cnt')})"
                cells.append(cell)
            for i, j, _ in vs:
                cells.append(chg(get(T[i]), get(T[j])))
            rows.append([label] + cells)

        line(f"Spend {cur}", lambda t: t["spend"], "money2")
        line("Impressions", lambda t: t["impr"], "n")
        line("Clicks", lambda t: t["clicks"], "n")
        line("CTR", lambda t: div(t["clicks"], t["impr"], 100), "pct2")
        line(f"CPC {cur}", lambda t: cost(t, t["clicks"]), "money2")
        line(f"CPM {cur}", lambda t: div(t["spend"], t["impr"], 1000), "money2")
        line("Landing page clicks", lambda t: t["lpc"], "n")
        if kind in ("lead", "mixed"):
            line("Form opens", lambda t: t["opens"], "n")
            line("Leads (LinkedIn)", lambda t: t["leads"], "cnt")
            line("Form completion", lambda t: div(t["leads"], t["opens"], 100), "pct")
            line(f"Cost per lead (LinkedIn) {cur}", lambda t: cost(t, t["leads"]), "money2", lambda t: t["leads"])
        if kind in ("web", "mixed"):
            line("Conversions (LinkedIn)", lambda t: t["conv"], "cnt")
            line("Conversion rate (of landing page clicks)", lambda t: div(t["conv"], t["lpc"], 100), "pct")
            line(f"Cost per conversion (LinkedIn) {cur}", lambda t: cost(t, t["conv"]), "money2", lambda t: t["conv"])
        if D.crm is not None:
            line("CRM leads", lambda t: t["crm_lead"], "cnt")
            line("CRM leads in ICP size", lambda t: div(t["crm_icp"], t["crm_lead"], 100), "pct")
            line("CRM leads under ICP size", lambda t: div(t["crm_small"], t["crm_lead"], 100), "pct")
            line("CRM leads over ICP size", lambda t: div(t["crm_large"], t["crm_lead"], 100), "pct")
            line("CRM MQLs (by date became MQL)", lambda t: t["crm_mql"], "cnt")
            line("CRM SQLs (by date became SQL)", lambda t: t["crm_sql"], "cnt")
            line(f"Cost per CRM lead {cur}", lambda t: cost(t, t["crm_lead"]), "money2")
            line(f"Cost per SQL {cur}", lambda t: cost(t, t["crm_sql"]), "money2", lambda t: t["crm_sql"])
            line(f"Pipeline created {cur}", lambda t: t["pipe"], "money0")
        print(f"### Campaign {c} ({', '.join(sorted(D.obj[c]))})\n")
        table(["Metric"] + [p[0] for p in periods] + [v[2] for v in vs], rows)
    print(f"Each campaign on its own objective. Platform counts are LinkedIn's; the CRM decides "
          f"leads and SQLs. Low volume: under {s['min_conversions']}. Results a week bar: {bar:.0f} per ad set.{note}\n")


def crm_lane(D, camps, cur_p, prev_p):
    cur = D.s["currency"]
    print(f"## The CRM is the judge, by campaign: {cur_p[0]} to {cur_p[1]} vs {prev_p[0]} to {prev_p[1]}\n")
    print("Join: utm_campaign = campaign name. Leads by create date, MQLs and SQLs by the date they became one, "
          "pipeline by deal create date.\n")
    crm_short(D, cur_p[1])
    if D.crm is None:
        print("INCOMPLETE: no crm-contacts*.csv - cost per SQL unknown.\n")
        return
    rows = []
    for c in camps:
        t = D.tot(lambda r, c=c: r["campaign"] == c, *cur_p, {c})
        p = D.tot(lambda r, c=c: r["campaign"] == c, *prev_p, {c})
        cps, cpp = cost(t, t["crm_sql"]), cost(p, p["crm_sql"])
        lowm = f" (low volume, {t['crm_sql']:.0f})" if D.mc and t["crm_sql"] < D.mc else ""
        rows.append([c, f(t["spend"], "money2"), f(t["crm_lead"], "cnt"),
                     f"{f(t['crm_icp'], 'cnt')} ({f(div(t['crm_icp'], t['crm_lead'], 100), 'pct')})",
                     f"{f(t['crm_small'], 'cnt')} ({f(div(t['crm_small'], t['crm_lead'], 100), 'pct')})",
                     f"{f(t['crm_large'], 'cnt')} ({f(div(t['crm_large'], t['crm_lead'], 100), 'pct')})",
                     f(t["crm_mql"], "cnt"), f(t["crm_sql"], "cnt"), f(div(t["crm_sql"], t["crm_lead"], 100), "pct"),
                     f(cost(t, t["crm_lead"]), "money2"), f(cps, "money2") + lowm, f(cpp, "money2"), chg(cps, cpp),
                     "direction only" if min(t["result"], t["crm_lead"]) < SMALL_COUNT
                     else f(div(t["result"], t["crm_lead"]), "money2"), f(t["deals"], "cnt"), f(t["pipe"], "money0")])
    table(["Campaign", f"Spend {cur}", "CRM leads", "In ICP size", "Under ICP size", "Over ICP size", "MQLs", "SQLs", "Lead to SQL", "Cost per CRM lead",
           "Cost per SQL", "Cost per SQL, before", "vs before", "LinkedIn results per CRM lead", "Deals",
           f"Pipeline {cur}"], rows)
    print(f"Target cost per SQL: {D.s['target_cost_per_sql']}. SQLs come from leads weeks earlier: say how sure you are, "
          "with the count. A guide campaign is judged on leads and MQLs, a demo campaign on SQLs.\n")


def trend(D, camps, weeks):
    cur = D.s["currency"]
    print(f"## Weekly trend, last {len(weeks)} full weeks (Mon-Sun), by campaign\n")
    for c in camps:
        rows = []
        for w0, w1 in weeks:
            t = D.tot(lambda r, c=c: r["campaign"] == c, w0, w1, {c})
            rows.append([f"wk {w0}", f(t["spend"], "money2"), f(div(t["clicks"], t["impr"], 100), "pct2"),
                         f(t["result"], "cnt"), f(cost(t, t["result"]), "money2"), f(t["crm_lead"], "cnt"),
                         f(t["crm_sql"], "cnt"), f(cost(t, t["crm_sql"]), "money2")])
        print(f"### Campaign {c}\n")
        table(["Week", f"Spend {cur}", "CTR", result_label(D.kind(c)), "Cost per result (LinkedIn)", "CRM leads",
               "CRM SQLs", "Cost per SQL"], rows)
        split_weeks(D, c, weeks)


def split_weeks(D, c, weeks):
    if D.crm is None:
        print("LinkedIn against the CRM by week: unknown (no CRM).\n")
        return
    parts, split = [], []
    for w0, w1 in weeks:
        t = D.tot(lambda r: r["campaign"] == c, w0, w1, {c})
        g, k = t["result"], t["crm_lead"]
        n = (w1 - w0).days + 1
        tag = f"wk {w0}" + (f" ({n} days)" if n != 7 else "")
        parts.append(f"{tag} {g:,.0f}/{k:,.0f}")
        if abs(g - k) >= 3 and min(g, k) < max(g, k) / 2:
            split.append(f"{tag}: LinkedIn {g:,.0f} against CRM {k:,.0f}")
    print(f"{c}: LinkedIn results / CRM leads by week: " + ", ".join(parts) + ".")
    if split:
        print("SPLIT: " + "; ".join(split) + ". Weekly counts are small: check that week now (the form "
              "sync for Lead generation, the Insight Tag and site form for Website conversions). One week does not "
              "date a break.\n")
    else:
        print("No week splits (a split is a gap of 3+ with one side under half the other).\n")


def moved_line(dim, name, t, p, bse, total, D):
    if not total or t["spend"] / total * 100 < MIN_SHARE:
        return ""
    why = []
    if p["spend"]:
        ch = (t["spend"] - p["spend"]) / p["spend"] * 100
        if abs(ch) >= MOVED_SPEND:
            why.append(f"spend {ch:+.0f}%")
    elif t["spend"]:
        why.append("new spend")
    mc = D.mc or 0
    c, b = cost(t, t["result"]), cost(bse, bse["result"])
    lowm = " (low volume)" if t["result"] < mc else ""
    if c and b and c >= 2 * b:
        why.append(f"cost per result 2x baseline{lowm}")
    elif c and b and c <= b / 2:
        why.append(f"cost per result half its baseline{lowm}")
    if not t["result"] and bse["result"] and t["spend"]:
        why.append("no results with spend")
    x, y = t["result"], p["result"]
    if y and max(x, y) >= mc and abs(x - y) / y * 100 >= MOVED_RESULTS:
        why.append(f"results {(x - y) / y * 100:+.0f}%")
    ct, cp = div(t["clicks"], t["impr"], 100), div(bse["clicks"], bse["impr"], 100)
    if ct and cp and abs(ct - cp) / cp * 100 >= MOVED_CTR:
        why.append(f"CTR {(ct - cp) / cp * 100:+.0f}% vs baseline")
    if why:
        MOVED.append((dim, name, ", ".join(why)))
    return ", ".join(why)


def by_adset(D, camps, cur_p, prev_p, base_p, total):
    cur, bar = D.s["currency"], float(D.s["min_results_week"])
    print(f"## By ad set: {cur_p[0]} to {cur_p[1]} vs {prev_p[0]} to {prev_p[1]} (baseline {base_p[0]} to {base_p[1]})\n")
    rows = []
    four = (cur_p[1] - dt.timedelta(27), cur_p[1])
    for c in camps:
        moved_line("Campaign", c, D.tot(lambda r, c=c: r["campaign"] == c, *cur_p),
                   D.tot(lambda r, c=c: r["campaign"] == c, *prev_p), D.tot(lambda r, c=c: r["campaign"] == c, *base_p),
                   total, D)
        for a in by_spend(D, {r["adset"] for r in D.rows if r["campaign"] == c}, lambda r: r["adset"]):
            pick = lambda r, a=a: r["adset"] == a
            t, p, bse, f4 = D.tot(pick, *cur_p), D.tot(pick, *prev_p), D.tot(pick, *base_p), D.tot(pick, *four)
            if not t["days"] and not p["days"]:
                continue
            wk4 = f4["result"] / 4
            why = moved_line("Ad set", a, t, p, bse, total, D)
            size = D.s["sizes"].get(a)
            rows.append([c, a, D.kind(("set", a)), f(t["spend"], "money2"), chg(t["spend"], p["spend"]),
                         f(t["result"], "cnt"), f(cost(t, t["result"]), "money2"), f(cost(bse, bse["result"]), "money2"),
                         f(div(t["clicks"], t["impr"], 100), "pct2"), f(cost(t, t["clicks"]), "money2"),
                         f(div(t["spend"], t["impr"], 1000), "money2"), f(t["lpc"]), f(cost(t, t["lpc"]), "money2"),
                         f"{wk4:.1f}" + (" (under bar)" if wk4 < bar else ""), f"{size:,}" if size else "unknown",
                         why or "-"])
    table(["Campaign", "Ad set", "Objective", f"Spend {cur}", "vs before", "Results (LinkedIn)", "Cost per result",
           "Cost per result, baseline", "CTR", "CPC", "CPM", "Landing page clicks", "Cost per landing page click",
           f"Results a week, last 4 weeks (bar {bar:.0f})", "Audience size", "Moved"], rows)


def print_moved(base_p):
    print("## Lines that moved\n")
    print(f"Moved = holds {MIN_SHARE}%+ of the period's LinkedIn spend, and spend changed {MOVED_SPEND}%+ vs the period "
          f"before, or new spend, or cost per result 2x or half its baseline ({base_p[0]} to {base_p[1]}), or results "
          f"changed {MOVED_RESULTS}%+ with enough volume, or CTR {MOVED_CTR}%+ off its baseline.\n")
    if not MOVED:
        print("- none\n")
    for dim, name, why in dict.fromkeys(MOVED):
        print(f"- {dim} {name}: {why}")
    print()


def ads(D, camps, weeks, pull):
    """Ad count, age, click-through by week; audit-linkedin's fatigue read."""
    print(f"## Ads: live count, age and click-through (full Mon-Sun weeks, {weeks[0][0]} to {weeks[-1][1]})\n")
    first, last = {}, {}
    t0 = min(r["date"] for r in D.rows)
    wk_set = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))
    wk_ad = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))
    for r in D.rows:
        if r["impr"] > 0:
            first[r["ad"]] = min(first.get(r["ad"], r["date"]), r["date"])
            last[r["ad"]] = max(last.get(r["ad"], r["date"]), r["date"])
        for w0, w1 in weeks:
            if w0 <= r["date"] <= w1:
                wk_set[r["adset"]][w0][0] += r["impr"]
                wk_set[r["adset"]][w0][1] += r["clicks"]
                wk_ad[r["ad"]][w0][0] += r["impr"]
                wk_ad[r["ad"]][w0][1] += r["clicks"]
    recent = pull - dt.timedelta(days=14)
    out, verdict = [], []
    labels = [w0.strftime("%b %d") for w0, _ in weeks]
    ctr_rows, ad_rows, ad_fat = [], [], []
    for c in camps:
        for a in by_spend(D, {r["adset"] for r in D.rows if r["campaign"] == c}, lambda r: r["adset"]):
            ads_ = sorted({r["ad"] for r in D.rows if r["adset"] == a})
            live = [n for n in ads_ if last.get(n) and last[n] >= recent]
            if not live:
                continue
            ages = [(pull - first[n]).days for n in live if n in first]
            old = sum(1 for n in live if n in first and (pull - first[n]).days >= AD_AGE_DAYS)
            earlier = sum(1 for n in live if first.get(n) == t0)
            plus = "+" if earlier else ""
            out.append([c, a, len(live), "under 4" if len(live) < MIN_ADS else "ok", min(ages) if ages else "-",
                        f"{max(ages)}{plus}" if ages else "-", f"{old} of {len(live)}",
                        f"{earlier} started before the export: read their start dates in linkedin.md" if earlier else "-"])
            ctr = [div(wk_set[a][w][1], wk_set[a][w][0], 100) for w, _ in weeks]
            ctr_rows.append([a] + [f(x, "pct2") for x in ctr])
            acct = [(sum(wk_set[x][w][0] for x in wk_set), sum(wk_set[x][w][1] for x in wk_set)) for w, _ in weeks]
            own = [tuple(wk_set[a][w]) for w, _ in weeks]
            fr = fatigue_read(own, [(t_[0] - o[0], t_[1] - o[1]) for t_, o in zip(acct, own)])
            verdict.append([a, fr["weeks"], fr["streak"], f(fr["f4"], "pct2"), f(fr["l4"], "pct2"), f(fr["change"], "pct"),
                            ", ".join(f(x, "pct2") for x in fr["last2"]), f(fr["rest_change"], "pct"),
                            f(fr["gap"], "pct"), fr["read"]])
            for n in sorted(live):
                own_ad = [tuple(wk_ad[n][w]) for w, _ in weeks]
                fa = fatigue_read(own_ad, [(t_[0] - o[0], t_[1] - o[1]) for t_, o in zip(acct, own_ad)], per_ad=True)
                ad_fat.append([a, n, fa["weeks"], f"{fa['clicks4']:.0f}", f(fa["f4"], "pct2"), f(fa["l4"], "pct2"),
                               f(fa["change"], "pct"), ", ".join(f(x, "pct2") for x in fa["last2"]),
                               f(fa["rest_change"], "pct"), f(fa["gap"], "pct"), fa["read"]])
            for n in live:
                lw = wk_ad[n][weeks[-1][0]]
                avg = [sum(wk_ad[n][w][0] for w, _ in weeks[-5:-1]), sum(wk_ad[n][w][1] for w, _ in weeks[-5:-1])]
                ad_rows.append([a, n, f"{first.get(n)}" + (" (or earlier)" if first.get(n) == t0 else ""),
                                f(lw[0], "n"), f(div(lw[1], lw[0], 100), "pct2"), f(div(avg[1], avg[0], 100), "pct2"),
                                chg(div(lw[1], lw[0], 100), div(avg[1], avg[0], 100))])
    print(f"Live = impressions in the 14 days before {pull} (Falco 4.7: at least {MIN_ADS}; 4.12: flag ads {AD_AGE_DAYS}+ "
          "days old). Age = days since the first impression in the export; an ad live on the export's first day started "
          "earlier (start dates in linkedin.md).\n")
    table(["Campaign", "Ad set", "Live ads", "Count", "Youngest (days)", "Oldest (days)", f"{AD_AGE_DAYS}+ days",
           "Note"], out)
    print("Weekly click-through by ad set:\n")
    table(["Ad set"] + labels, ctr_rows)
    print("Fatigue read (audit-linkedin's rule): " + RULE_TEXT + "\n")
    table(["Ad set", "Weeks of data", "Weeks falling in a row", "CTR 4 weeks before", "CTR last 2 weeks", "Change",
           "Last 2 weeks", "Rest of account", "Gap (points)", "Read"], verdict)
    print("Fatigue read by live ad (same rule):\n")
    table(["Ad set", "Ad", "Weeks of data", "Clicks a week, 4 before", "CTR 4 weeks before", "CTR last 2 weeks", "Change",
           "Last 2 weeks", "Rest of account", "Gap (points)", "Read"], ad_fat)
    print("Live ads, last week against the 4 weeks before it:\n")
    table(["Ad set", "Ad", "First impression", "Impressions last week", "CTR last week", "CTR 4 weeks before", "Change"],
          ad_rows)


def penetration(client_dir, D, end):
    print("## Audience penetration and frequency (Falco, scaling-strategy; sizes from linkedin.md audience_sizes)\n")
    reach = {}
    for tag in ("30d", "60d"):
        p = audit.newest(client_dir, f"linkedin-adset-reach-{tag}*.csv")
        if not p:
            print(f"- No {tag} reach export: penetration {tag} unknown.")
            continue
        w = file_window(p)
        if w and w[1] != end:
            print(f"- {tag} reach export covers {w[0]} to {w[1]}, not up to {end}: STALE, re-pull it with this week's export.")
        _, rows = read_export(p, {"Account Name"})
        for r in rows:
            reach[(r["Ad Set Name"], tag)] = (num(r["Reach"]), num(r["Average Frequency"]))
    print()
    out = []
    for a in by_spend(D, {r["adset"] for r in D.rows}, lambda r: r["adset"]):
        size = D.s["sizes"].get(a)
        r30, r60 = reach.get((a, "30d")), reach.get((a, "60d"))
        if not (r30 or r60):
            continue
        p30 = div(r30[0], size, 100) if r30 and size else None
        p60 = div(r60[0], size, 100) if r60 and size else None
        read = "unknown"
        if p30 is not None and p60 is not None:
            read = ("raise budget (under Falco's bar)" if p30 < PEN_30 or p60 < PEN_60 else
                    "healthy" if p30 >= PEN_HEALTHY else "between bars")
        fw = r30[1] / (30 / 7) if r30 else None
        out.append([D.camp_of.get(a, "-"), a, f"{size:,}" if size else "unknown", f(r30[0] if r30 else None),
                    f(p30, "pct"), f(r60[0] if r60 else None), f(p60, "pct"), read,
                    f"{r30[1]:.2f}" if r30 else "-", f"{fw:.2f}" if fw is not None else "-"])
    table(["Campaign", "Ad set", "Audience size", "Reach 30d", "Penetration 30d", "Reach 60d", "Penetration 60d",
           "Read (30d<25% or 60d<40% raise; 35%+ healthy)", "Avg frequency 30d", "Frequency a week, 30d"], out)
    print(f"Raise budget is a draft, never on an ad set whose demographics show the wrong people (fix who it reaches "
          f"first). Over 100% = the audience size in linkedin.md is out of date. Frequency over {FREQ_WEEK_MAX:.0f} a week "
          "supports a fatigue read, never makes one.\n")


def pick_demographics(client_dir, a, b):
    """Per facet, the export whose window matches [a, b]; else the narrowest window ending last."""
    out = {}
    for path in glob.glob(os.path.join(client_dir, audit.LI, "linkedin-demographics-*_*.csv")):
        m = re.match(r"linkedin-demographics-(.+?)_\d{4}-\d\d-\d\d_\d{4}-\d\d-\d\d\.csv$", os.path.basename(path))
        w = file_window(path)
        if not m or not w:
            continue
        facet = m.group(1)
        score = (w == (a, b), w[1], -(w[1] - w[0]).days)
        if facet not in out or score > out[facet][0]:
            out[facet] = (score, path)
    return {k: v[1] for k, v in out.items()}


def who(client_dir, D, camps, a, b):
    print(f"## Who you paid for (professional demographics, by campaign; read period {a} to {b})\n")
    files = pick_demographics(client_dir, a, b)
    if not files:
        print("No demographics exports - unknown. Pull them with the weekly export (Falco: weekly, non-negotiable).\n")
        return
    wins = {file_window(p) for p in files.values()}
    for w in wins:
        if w != (a, b):
            print(f"- The demographics cover {w[0]} to {w[1]}, not the read period: re-pull them for {a} to {b} "
                  "to see who this period paid for.")
    print("LinkedIn's demographics are approximate and hide small values: shares are of the impressions shown.\n")
    cols = {"company-size": "Company size", "seniority": "Job seniority", "job-function": "Job function",
            "job-title": "Job title", "industry": "Company industry", "location": "Country/Region", "company": "Company"}
    data = {}
    for facet, path in files.items():
        if facet in cols:
            data[facet] = read_export(path, {cols[facet]})[1]
    lo, hi = D.s["icp"] or (50, 500)
    summary = []
    for c in camps:
        line = [c]
        for facet, test in (("company-size", "small"), ("company-size", "large"), ("seniority", "low")):
            rr = [r for r in data.get(facet, []) if r["Campaign Name"] == c]
            tot = sum(num(r["Impressions"]) for r in rr)
            col = cols[facet]
            if test == "small":
                x = sum(num(r["Impressions"]) for r in rr if r[col].lower() in SMALL_SIZES)
            elif test == "large":
                x = sum(num(r["Impressions"]) for r in rr if r[col] in LARGE_SIZES)
            else:
                x = sum(num(r["Impressions"]) for r in rr if r[col].lower() in LOW_SENIORITY)
            line.append(f(div(x, tot, 100), "pct") if rr else "-")
        rr = [r for r in data.get("location", []) if r["Campaign Name"] == c]
        tot = sum(num(r["Impressions"]) for r in rr)
        out_m = sum(num(r["Impressions"]) for r in rr
                    if D.s["target_market"].lower() == "europe" and r["Country/Region"].lower() not in EUROPE)
        line.append(f(div(out_m, tot, 100), "pct") if rr and D.s["target_market"].lower() == "europe" else "-")
        summary.append(line)
    table(["Campaign", f"Impressions under {lo} employees", f"Over {hi}", "Low seniority (Entry, Training, Unpaid)",
           f"Outside target_market ({D.s['target_market']})"], summary)
    for facet in ("job-function", "seniority", "company-size", "job-title"):
        if facet not in data:
            continue
        col = cols[facet]
        for c in camps:
            rr = sorted([r for r in data[facet] if r["Campaign Name"] == c], key=lambda r: -num(r["Impressions"]))
            if not rr:
                continue
            tot = sum(num(r["Impressions"]) for r in rr)
            rows = [[r[col], f(num(r["Impressions"])), f(div(num(r["Impressions"]), tot, 100), "pct"),
                     f(num(r.get("Average CTR")) * 100, "pct2"), f(num(r.get("Leads")) + num(r.get("Conversions")), "cnt")]
                    for r in rr[:8]]
            print(f"{col} - {c} (top {min(8, len(rr))} of {len(rr)} shown by LinkedIn):\n")
            table([col, "Impressions", "Share", "CTR", "Results"], rows)


def month_bounds(d):
    a = d.replace(day=1)
    return a, (a + dt.timedelta(32)).replace(day=1) - dt.timedelta(1)


def load_budget(client_dir, month):
    name = f"budget_{month:%Y-%m}.csv"
    path = os.path.join(client_dir, "raw", "budget", name)
    if not os.path.exists(path):
        return None, None, name
    rows, total = [], None
    with open(path, encoding="utf-8-sig") as fh:
        for x in csv.DictReader(fh):
            if (x.get("Channel") or "").strip().lower() != "linkedin":
                continue
            c, bud = (x.get("Campaign") or "").strip(), (x.get("Monthly budget") or "").strip()
            if c.upper() == "TOTAL":
                total = num(bud) if bud else None
            elif c:
                rows.append((c, num(bud) if bud else None))
    return rows, total, name


def spend_by_campaign(rows, a, b):
    out = defaultdict(float)
    for r in in_range(rows, a, b):
        out[r["campaign"]] += r["spend"]
    return out


def brief_dates(client_dir, c, ms, me):
    path = os.path.join(client_dir, "projects", "campaigns", c, "brief.md")
    if not os.path.exists(path):
        return None
    m = re.search(r'dates:\s*\{\s*start:\s*"(\d{4}-\d\d-\d\d)"\s*,\s*end:\s*"(\d{4}-\d\d-\d\d)"',
                  open(path, encoding="utf-8").read())
    if not m:
        return None
    a, b = max(ms, dt.date.fromisoformat(m.group(1))), min(me, dt.date.fromisoformat(m.group(2)))
    return (a, b) if a <= b and (a > ms or b < me) else None


def pacing(client_dir, rows, asof, cur):
    """Month to date against the budget sheet (report-google's pacing, LinkedIn rows)."""
    ms, me = month_bounds(asof)
    gone, total_days, left = asof.day, me.day, me.day - asof.day
    print(f"## Budget pacing, {ms:%B %Y}, data as of {asof} (day {gone} of {total_days}, {left} days left)\n")
    brows, sheet_total, name = load_budget(client_dir, ms)
    if brows is None:
        print(f"- INCOMPLETE: no raw/budget/{name}. Pacing needs the month's budget sheet saved as CSV.\n")
        return
    spent = spend_by_campaign(rows, ms, asof)
    w0 = max(ms, asof - dt.timedelta(6))
    wdays = (asof - w0).days + 1
    last7 = spend_by_campaign(rows, w0, asof)
    budgets = dict(brows)
    names = [c for c, _ in brows] + sorted(c for c in spent if c not in budgets and spent[c])
    print(f"| Campaign | Monthly budget {cur} | Spent to date | Expected to date | Pace | Projected month-end | vs budget | "
          f"Needed per day | Last {wdays} days per day | Flag |")
    print("|---|---|---|---|---|---|---|---|---|---|")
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
              f"{f(proj, 'money0')} | {chg(proj, bud) if bud else '-'} | {f(need, 'money0')} | {f(per_day, 'money0')} | {flag} |")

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
        win = brief_dates(client_dir, c, ms, me) if c in budgets and bud and sp and flag is None else None
        row(c, bud, sp, last7.get(c, 0.0), flag, win)
    row_sum = sum(x for _, x in brows if x)
    row("TOTAL", sheet_total if sheet_total is not None else row_sum, sum(spent.values()), sum(last7.values()), total=True)
    print("\nChecks:")
    if windows:
        print(f"- Paced over the campaign days inside the month, from the brief: {'; '.join(windows)}.")
    if sheet_total is None:
        print("- Sheet has no LinkedIn TOTAL row: total = the campaign rows added up.")
    else:
        ok = abs(row_sum - sheet_total) < 0.5
        print(f"- LinkedIn campaign rows add up to the LinkedIn TOTAL row: {'PASS' if ok else 'FAIL'} "
              f"({row_sum:,.0f} vs {sheet_total:,.0f})")
    tot_bud = sheet_total if sheet_total is not None else row_sum
    if tot_bud:
        target = tot_bud / total_days
        daily = defaultdict(float)
        for r in in_range(rows, w0, asof):
            daily[r["date"]] += r["spend"]
        spikes = [f"{d} ({v:,.0f})" for d, v in sorted(daily.items()) if v > target * SPIKE / 100]
        print(f"- Days over {SPIKE}% of the daily target ({target:,.0f}) in the last {wdays} days: "
              f"{', '.join(spikes) if spikes else 'none'}")
    print(f"- Pace = spent to date / expected to date; on pace = {PACE_LOW}-{PACE_HIGH}%. Projected month-end = spent "
          f"to date + the last {wdays} days' average x days left. Needed per day = (budget - spent) / days left. "
          "LinkedIn budgets sit on the ad set; the sheet is by campaign.")
    print(f"- Budgets read from raw/budget/{name}, Channel = LinkedIn. The sheet is never written to.\n")


def close_month(client_dir, rows, ms, me, cur):
    print(f"## Budget close, {ms:%B %Y}\n")
    brows, sheet_total, name = load_budget(client_dir, ms)
    if brows is None:
        print(f"- INCOMPLETE: no raw/budget/{name}.\n")
        return
    miss = coverage(rows, ms, me)
    if miss:
        print(f"- INCOMPLETE: {len(miss)} days of {ms:%B} are not in the file. The close below is partial.\n")
    spent = spend_by_campaign(rows, ms, me)
    budgets = dict(brows)
    names = [c for c, _ in brows] + sorted(c for c in spent if c not in budgets and spent[c])
    out = []
    for c in names + ["TOTAL"]:
        if c == "TOTAL":
            bud, sp, flag = (sheet_total if sheet_total is not None else sum(x for _, x in brows if x)), \
                sum(spent.values()), None
        else:
            bud, sp = budgets.get(c), spent.get(c, 0.0)
            flag = "NO BUDGET ROW" if c not in budgets else "budget cell empty" if bud is None else \
                "BUDGET ROW, NO SPEND" if not sp else None
        share = div(sp, bud, 100)
        if flag is None:
            flag = "-" if share is None else "UNDER" if share < PACE_LOW else "OVER" if share > PACE_HIGH else "on plan"
        out.append([c, f(bud, "money0"), f(sp, "money0"), f(sp - bud, "money0") if bud is not None else "-",
                    f(share, "pct0"), flag])
    table(["Campaign", f"Budget {cur}", "Spent", "Difference", "% of budget", "Flag"], out)
    nxt = me + dt.timedelta(1)
    nrows, _, nname = load_budget(client_dir, nxt)
    print(f"- Next month's sheet raw/budget/{nname}: "
          f"{'found' if nrows is not None else 'NOT FOUND - type the approved budgets in before the first weekly read'}")
    print(f"- On plan = {PACE_LOW}-{PACE_HIGH}% of budget. Budgets read from raw/budget/{name}, Channel = LinkedIn.\n")


def by_ad(D, c, a, b):
    cur = D.s["currency"]
    print(f"## By ad: campaign {c}, {a} to {b}\n")
    rows = []
    for ad in by_spend(D, {r["ad"] for r in D.rows if r["campaign"] == c}, lambda r: r["ad"]):
        t = D.tot(lambda r, ad=ad: r["ad"] == ad, a, b)
        if not t["days"]:
            continue
        rows.append([D.set_of[ad], ad, f(t["spend"], "money2"), f(t["impr"]), f(div(t["clicks"], t["impr"], 100), "pct2"),
                     f(t["lpc"]), f(t["result"], "cnt"), f(cost(t, t["result"]), "money2")])
    table(["Ad set", "Ad", f"Spend {cur}", "Impressions", "CTR", "Landing page clicks", "Results (LinkedIn)",
           "Cost per result"], rows)
    print("Results by ad are LinkedIn's. The CRM splits by ad only when utm_content carries the ad name (audit T2).\n")


# ---------- main ----------

def last_full_week(today):
    end = today - dt.timedelta(today.weekday() + 1)
    return end - dt.timedelta(6), end


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("client_dir")
    ap.add_argument("read", choices=["weekly", "monthly", "custom", "check"])
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    ap.add_argument("--start", type=dt.date.fromisoformat)
    ap.add_argument("--end", type=dt.date.fromisoformat)
    ap.add_argument("--campaign", help="custom only: one campaign, by its exact name")
    ap.add_argument("--by", choices=["adset", "ad"], help="custom only: ad set table (default) or the ads of --campaign")
    a = ap.parse_args()
    if a.by == "ad" and not (a.read == "custom" and a.campaign):
        sys.exit("--by ad needs custom and --campaign")
    d = a.client_dir
    s, notes = load_settings(d)
    cur = s["currency"]
    path = audit.newest(d, "linkedin-ad-performance-daily*.csv")
    if not path:
        sys.exit("No linkedin-ad-performance-daily*.csv in raw/performance/linkedin. Give the export instructions in "
                 "SKILL.md and stop.")
    head, rows = load_ads(path)
    if not rows:
        sys.exit("no ad-day rows")
    camps_all = {r["campaign"] for r in rows}
    crm, crm_last, nojoin, cpath, dpath = load_crm(d, s, camps_all)
    D = Data(rows, crm, s, crm_last)
    first, lastday = min(r["date"] for r in rows), max(r["date"] for r in rows)
    files = {"ads": path, "head": len(head), "crm": cpath, "crm_last": crm_last, "deals": dpath,
             "reach_30d": audit.newest(d, "linkedin-adset-reach-30d*.csv"),
             "reach_60d": audit.newest(d, "linkedin-adset-reach-60d*.csv"),
             "demo": {os.path.basename(p): p for p in glob.glob(os.path.join(d, audit.LI, "linkedin-demographics-*.csv"))}}
    header(s, files, rows, notes, a.today, D)
    if crm_last and crm_last < lastday:
        print(f"INCOMPLETE: the CRM file ends {crm_last}, before the ad file ({lastday}).\n")
    camps = by_spend(D, camps_all, lambda r: r["campaign"])

    if a.read == "check":
        file_check(D)
        tracking(D, (first, lastday), None, nojoin)
        print("Check mode: the 'before' columns are empty by design (whole file, no comparison period).\n")
        return

    if a.read == "weekly":
        ws, we = last_full_week(a.today)
        ps, pe = ws - dt.timedelta(7), we - dt.timedelta(7)
        n = int(s["trend_weeks"])
        avg_p = (ps - dt.timedelta(28), ps - dt.timedelta(1))
        base_p = (ws - dt.timedelta(7 * n), ps - dt.timedelta(1))
        if we > lastday:
            print(f"INCOMPLETE: the week ends {we}, the data ends {lastday}.\n")
        if avg_p[0] < first:
            print(f"Note: the 4-week average starts {avg_p[0]}, before the data ({first}): it is short.\n")
        live = [c for c in camps if D.tot(lambda r, c=c: r["campaign"] == c, base_p[0], we)["days"]]
        file_check(D)
        four = (we - dt.timedelta(27), we)
        tracking(D, four, (four[0] - dt.timedelta(28), four[0] - dt.timedelta(1)), nojoin)
        print(f"## Scorecard by campaign: last full week {ws} to {we} vs week before {ps} to {pe}\n")
        print(f"4-wk avg = average week of {avg_p[0]} to {avg_p[1]} (the 4 weeks before the week before).\n")
        scorecard(D, live, [("Last week", ws, we), ("Week before", ps, pe), ("4-wk avg", *avg_p)],
                  [(0, 1, "vs week before"), (0, 2, "vs 4-wk avg")], scale={2: 4})
        crm_lane(D, live, four, (four[0] - dt.timedelta(28), four[0] - dt.timedelta(1)))
        weeks = full_weeks(we, n)
        trend(D, live, weeks)
        total = sum(r["spend"] for r in in_range(rows, ws, we))
        by_adset(D, live, (ws, we), (ps, pe), base_p, total)
        print_moved(base_p)
        ads(D, live, weeks, we + dt.timedelta(1))
        penetration(d, D, lastday)
        who(d, D, live, ws, we)
        pacing(d, rows, lastday, cur)

    elif a.read == "monthly":
        n = int(s["trend_months"])
        ms, me = month_bounds(a.today.replace(day=1) - dt.timedelta(1))
        months, x = [], ms
        for _ in range(n):
            months.insert(0, month_bounds(x))
            x = x.replace(day=1) - dt.timedelta(1)
        have = [m for m in months if m[1] >= first]
        if len(have) < len(months):
            print(f"Note: {len(months) - len(have)} of the {n} trend months are before the data ({first}): left out.\n")
        months = have
        if me > lastday:
            print(f"INCOMPLETE: {ms:%B %Y} ends {me}, the data ends {lastday}.\n")
        ps, pe = months[-2] if len(months) > 1 else month_bounds(ms - dt.timedelta(1))
        base_p = (months[0][0], ps - dt.timedelta(1)) if len(months) > 2 else (ps, pe)
        live = [c for c in camps if D.tot(lambda r, c=c: r["campaign"] == c, months[0][0], me)["days"]]
        file_check(D)
        tracking(D, (ms, me), (ps, pe), nojoin)
        print(f"## Scorecard by campaign: {ms:%B %Y} vs {ps:%B %Y}, {len(months)}-month trend\n")
        scorecard(D, live, [(f"{m0:%b %Y}", m0, m1) for m0, m1 in months],
                  [(len(months) - 1, len(months) - 2, "vs month before")] if len(months) > 1 else [])
        crm_lane(D, live, (ms, me), (ps, pe))
        total = sum(r["spend"] for r in in_range(rows, ms, me))
        by_adset(D, live, (ms, me), (ps, pe), base_p, total)
        print_moved(base_p)
        wend = me - dt.timedelta((me.weekday() + 1) % 7)
        ads(D, live, full_weeks(wend, int(s["trend_weeks"])), me + dt.timedelta(1))
        penetration(d, D, lastday)
        who(d, D, live, ms, me)
        close_month(d, rows, ms, me, cur)

    else:
        if not (a.start and a.end):
            sys.exit("custom needs --start and --end")
        live = camps
        if a.campaign:
            if a.campaign not in camps_all:
                sys.exit(f"no campaign named '{a.campaign}' in the file")
            live = [a.campaign]
        miss = coverage(rows, a.start, a.end)
        n_days = (a.end - a.start).days + 1
        prev = (a.start - dt.timedelta(n_days), a.start - dt.timedelta(1))
        print(f"## Custom read: {a.start} to {a.end}{', campaign ' + a.campaign + ' only' if a.campaign else ''}"
              f"{' - INCOMPLETE: ' + str(len(miss)) + ' days have no row' if miss else ''}\n")
        tracking(D, (a.start, a.end), prev, nojoin)
        note = "" if prev[0] >= first else f" The period before starts before the data ({first}): it is short."
        print(f"## Scorecard by campaign: {a.start} to {a.end} vs the same number of days before ({prev[0]} to {prev[1]})\n")
        scorecard(D, live, [("Window", a.start, a.end), ("Period before", *prev)], [(0, 1, "vs before")], note=note)
        crm_lane(D, live, (a.start, a.end), prev)
        total = sum(r["spend"] for r in in_range(rows, a.start, a.end) if r["campaign"] in live)
        by_adset(D, live, (a.start, a.end), prev, prev, total)
        print(f"## LinkedIn against the CRM, week by week, {a.start} to {a.end}\n")
        cw, x = [], a.start
        while x <= a.end:
            cw.append((x, min(x + dt.timedelta(6), a.end)))
            x += dt.timedelta(7)
        for c in live:
            split_weeks(D, c, cw)
        if a.by == "ad":
            by_ad(D, a.campaign, a.start, a.end)
        who(d, D, live, a.start, a.end)


if __name__ == "__main__":
    main()
