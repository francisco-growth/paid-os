"""report-google: Google Search numbers for the weekly, monthly or custom read.

Every number in the report comes from here. Claude only reads the output.
Stdlib only, called by path. Exports are read by mine-search-terms' google_export.py:

  python -I report_google.py <client_dir> weekly  [--today YYYY-MM-DD]
  python -I report_google.py <client_dir> monthly [--today YYYY-MM-DD]
  python -I report_google.py <client_dir> custom --start YYYY-MM-DD --end YYYY-MM-DD [--campaign <exact name> [--by adgroup]]
  python -I report_google.py <client_dir> check   [--today YYYY-MM-DD]

Built on: Corey Haines' weekly scorecard (spend, leads, cost per lead, lead to
SQL, SQLs, cost per SQL, impression share, top wasted search terms); lost to rank
against lost to budget from Google's impression share figures, as in audit-google;
the layout of report-meta (weekly, monthly, pacing, a CRM lane).
Learned from: Silvio Perez (AdConversion), https://www.adconversion.com.

Rules built in:
- Every number is split by campaign theme (brand, nonbrand, competitor). Brand is
  printed in its own table. There is no account-wide row, except TOTAL in pacing.
- Counted conversions are lead actions only (google.md lead_actions, counted =
  Include in conversions Yes). Each lead action has its own line and cost; their
  sum is a count only. A non-lead action counted prints CHECK TRACKING.
- The CRM is the judge: leads by create date, SQLs by the date they became SQL,
  pipeline by deal create date. Join: utm_campaign = the Google campaign name.
- A day with no row and no campaign running is not missing data (report-meta's rule).
- Visibility across days and campaigns: eligible impressions = impressions /
  impression share; impression share = total impressions / total eligible; lost to
  rank and lost to budget weighted by eligible impressions. "> 90%" and "< 10%" are
  ranges. Any confirmed loss to budget is flagged, however small; "< 10%" alone cannot
  confirm one. Everything else is compared with the client's own past, never a benchmark.

Reads, from <client_dir>:
  raw/performance/google/google-campaign-daily*.csv      (spend, clicks, visibility)
  raw/performance/google/google-conversion-actions*.csv  (by campaign and day: which actions count)
  raw/performance/google/google-keyword*.csv             (custom --by adgroup only)
  raw/crm/crm-contacts*.csv, crm-deals*.csv
  raw/budget/budget_YYYY-MM.csv                          (Google rows)
  projects/optimise/search-terms-<pull date>.md          (the latest mine-search-terms read, quoted)
  wiki/google.md "Report settings", wiki/context.md "Reporting"
Pacing is report-meta's.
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
sys.dont_write_bytecode = True  # no cache files next to the script it imports

# One Google reader in paid-os: mine-search-terms' google_export.py.
_spec = importlib.util.spec_from_file_location("google_export", os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "mine-search-terms", "scripts", "google_export.py"))
gx = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gx)
newest, read_google, val, GOOGLE = gx.newest, gx.read_google, gx.val, gx.GOOGLE
PROSPECTING = ["nonbrand", "competitor", "unlabelled"]

MOVED_SPEND = 30    # a line moved when spend changed this much (%) vs the period before
MIN_SHARE = 5       # ...and holds at least this share (%) of the period's Google spend
MOVED_RESULTS = 50  # ...or a lead action changed this much (%), with min_conversions in one period
MOVED_POINTS = 10   # ...or impression share, lost to rank or lost to budget moved this many points (settled values only)
PACE_LOW, PACE_HIGH = 90, 110
SPIKE = 150
MOVED = []


# ---------- load ----------

def load_settings(client_dir):
    s = {"currency": "EUR", "timezone": "unknown", "trend_weeks": "8", "trend_months": "3",
         "campaign_naming": "unknown", "campaign_themes": "unknown", "lead_actions": "unknown", "target_cpa": "unknown",
         "target_cost_per_sql": "unknown", "min_conversions": "unknown", "crm_google": "Paid Search / Google",
         "crm_created": "Create Date", "crm_sql_date": "Became a Sales Qualified Lead Date",
         "crm_campaign": "utm_campaign", "crm_source": "Original Traffic Source",
         "crm_source_detail": "Original Traffic Source Drill-Down 1", "crm_deal_amount": "Amount"}
    s.update(gx.read_section(os.path.join(client_dir, "wiki", "context.md"), "Reporting") or {})
    g = os.path.join(client_dir, "wiki", "google.md")
    notes = []
    if not os.path.exists(g):
        notes.append("no wiki/google.md - Report settings unknown, run update-client-context first")
    s.update(gx.read_section(g, "Report settings") or {})
    if s["min_conversions"] in ("", "unknown"):
        notes.append("min_conversions missing in google.md section 5 - low volume is not marked; add it (10 is the usual)")
    if s["lead_actions"] in ("", "unknown"):
        notes.append("lead_actions unknown in google.md - lead conversions cannot be counted; ask which actions are leads")
    return s, notes


def num(v):
    return val(v)[0] or 0.0


def day_of(v):
    try:
        return dt.date.fromisoformat((v or "").strip()[:10])
    except ValueError:
        return None


def load_campaign_days(path, s, notes):
    _, _, rows = read_google(path)
    out, themes = [], {}
    for r in rows:
        d = day_of(r.get("Day"))
        if not d:
            continue
        name = r["Campaign"]
        if name not in themes:
            th, warn = gx.theme_of(name, s["campaign_naming"], s["campaign_themes"])
            themes[name] = th
            if warn:
                notes.append(warn)
        out.append({"date": d, "campaign": name, "theme": themes[name], "spend": num(r.get("Cost")),
                    "clicks": num(r.get("Clicks")), "impr": num(r.get("Impr.")), "conv": num(r.get("Conversions")),
                    "is": r.get("Search impr. share"), "rank": r.get("Search lost IS (rank)"),
                    "bud": r.get("Search lost IS (budget)"), "top": r.get("Search top IS"),
                    "budget": num(r.get("Budget")), "bid": r.get("Bid strategy type", ""),
                    "type": r.get("Campaign type", "")})
    return out, themes


def load_actions(path, s, notes):
    """Rows by campaign, day and action. A by-month export cannot split a week: flagged."""
    if not path:
        notes.append("INCOMPLETE: no google-conversion-actions*.csv - lead conversions unknown")
        return [], False
    _, _, rows = read_google(path)
    by_day = bool(rows) and "Day" in rows[0]
    if not by_day:
        notes.append("conversion actions export is by month, not by day: lead conversions are INCOMPLETE for any "
                     "window that is not whole months; re-pull it segmented by Day")
    out = []
    for r in rows:
        if by_day:
            d = day_of(r.get("Day"))
        else:
            try:
                d = dt.datetime.strptime(r.get("Month", ""), "%B %Y").date()
            except ValueError:
                d = None
        if d:
            out.append({"date": d, "campaign": r["Campaign"], "action": r["Conversion action"],
                        "counted": r.get("Include in conversions", "").lower() == "yes",
                        "conv": num(r.get("Conversions"))})
    return out, by_day


def load_crm(client_dir, s, camps):
    """CRM events joined on utm_campaign = campaign name: (kind, date, campaign, amount)."""
    cpath = newest(client_dir, "raw/crm", "crm-contacts*.csv")
    dpath = newest(client_dir, "raw/crm", "crm-deals*.csv")
    if not cpath:
        return None, None, 0, None
    src_set = {x.strip().lower() for x in s["crm_google"].split(",")}
    ev, last, nojoin = [], None, []
    with open(cpath, encoding="utf-8-sig") as fh:
        for x in csv.DictReader(fh):
            created = day_of(x.get(s["crm_created"]))
            if created and (last is None or created > last):
                last = created
            camp = (x.get(s["crm_campaign"]) or "").strip()
            if camp not in camps:
                src = f"{(x.get(s['crm_source']) or '').strip()} / {(x.get(s['crm_source_detail']) or '').strip()}".lower()
                if src in src_set and created:
                    nojoin.append(created)
                continue
            if created:
                ev.append(("lead", created, camp, 0.0))
            q = day_of(x.get(s["crm_sql_date"]))
            if q:
                ev.append(("sql", q, camp, 0.0))
    if dpath:
        with open(dpath, encoding="utf-8-sig") as fh:
            for x in csv.DictReader(fh):
                camp = (x.get(s["crm_campaign"]) or "").strip()
                d = day_of(x.get(s["crm_created"]))
                if camp in camps and d:
                    ev.append(("deal", d, camp, num(x.get(s["crm_deal_amount"]))))
    return ev, last, nojoin, dpath


# ---------- maths ----------

def div(a, b, mult=1):
    return None if a is None or b in (None, 0) else a / b * mult


def budget_flag(low, high):
    """Any confirmed loss to budget is flagged. Google's "< 10%" alone cannot confirm one."""
    if round(low, 1) > 0:
        return " (LOSING TO BUDGET)"
    return "" if round(high, 1) == 0 else " (unknown, Google shows under 10%)"


def vis(rows):
    """Impression share, lost to rank, lost to budget, top share as (low, high) ranges, weighted by eligible
    impressions (audit-google's method). None when no row has an impression share."""
    impr = el_lo = el_mid = bound_impr = 0.0
    el_hi = 0.0
    acc = defaultdict(float)
    for r in rows:
        i = r["impr"]
        if i <= 0:
            continue
        isv, isb = val(r["is"])
        if isv is None:
            continue
        impr += i
        lo, hi = (isv, 100.0) if isb == ">" else ((0.0, isv) if isb == "<" else (isv, isv))
        if isb:
            bound_impr += i
        e_lo = i / (hi / 100)
        e_hi = i / (lo / 100) if lo > 0 else None
        e_mid = i / (isv / 100)
        el_lo += e_lo
        el_hi = None if (el_hi is None or e_hi is None) else el_hi + e_hi
        el_mid += e_mid
        for key in ("rank", "bud", "top"):
            v, b = val(r[key])
            v = 0.0 if v is None else v
            vlo, vhi = (v, 100.0) if b == ">" else ((0.0, v) if b == "<" else (v, v))
            acc[key + "_lo"] += vlo * e_mid
            acc[key + "_hi"] += vhi * e_mid
    if not el_mid:
        return None
    is_lo = impr / el_hi * 100 if el_hi else 0.0
    is_hi = min(100.0, impr / el_lo * 100)
    out = {"is": (is_lo, is_hi), "eligible": el_mid, "bound_share": div(bound_impr, impr, 100)}
    for key in ("rank", "bud", "top"):
        out[key] = (acc[key + "_lo"] / el_mid, acc[key + "_hi"] / el_mid)
    if out["rank"][0] > out["bud"][1]:
        out["constraint"] = "rank"
    elif out["bud"][0] > out["rank"][1]:
        out["constraint"] = "budget"
    else:
        out["constraint"] = "unclear (ranges overlap)"
    return out


def cost(t, x):
    """Spend per x; None when the period has no Google data (spend 0 there is not a cost)."""
    return div(t["spend"], x) if t["days"] else None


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
            "read as no delivery, confirm in Google Ads")


class Data:
    def __init__(self, days, actions, crm, leads, s):
        self.days, self.actions, self.crm, self.leads, self.s = days, actions, crm, leads, s
        self.mc = None if s["min_conversions"] in ("", "unknown") else float(s["min_conversions"])
        self.lead_names = sorted({a["action"] for a in actions if leads is not None and a["action"].lower() in leads},
                                 key=lambda x: [l for l in (leads or [])].index(x.lower()) if leads else 0)

    def tot(self, camps, a, b):
        """Totals for a set of campaigns over [a, b]."""
        rows = [r for r in in_range(self.days, a, b) if r["campaign"] in camps]
        t = {"spend": sum(r["spend"] for r in rows), "clicks": sum(r["clicks"] for r in rows),
             "impr": sum(r["impr"] for r in rows), "conv_file": sum(r["conv"] for r in rows),
             "days": len({r["date"] for r in rows}), "lead": defaultdict(float), "nonlead": defaultdict(float),
             "counted": 0.0, "crm_lead": 0, "crm_sql": 0, "deals": 0, "pipe": 0.0}
        for x in in_range(self.actions, a, b):
            if x["campaign"] not in camps or not x["counted"]:
                continue
            t["counted"] += x["conv"]
            if self.leads is not None and x["action"].lower() in self.leads:
                t["lead"][x["action"]] += x["conv"]
            else:
                t["nonlead"][x["action"]] += x["conv"]
        t["lead_sum"] = sum(t["lead"].values()) if self.leads is not None else None
        if self.crm is not None:
            for kind, d, camp, amt in self.crm:
                if camp in camps and a <= d <= b:
                    if kind == "lead":
                        t["crm_lead"] += 1
                    elif kind == "sql":
                        t["crm_sql"] += 1
                    else:
                        t["deals"] += 1
                        t["pipe"] += amt
        t["vis"] = vis(rows)
        return t


# ---------- format ----------

def f(v, kind):
    if v is None:
        return "-"
    if kind == "money2":
        return f"{v:,.2f}"
    if kind == "money0":
        return f"{v:,.0f}"
    if kind == "pct":
        return f"{v:.1f}%"
    if kind == "pct0":
        return f"{v:.0f}%"
    if kind == "n1":
        return f"{v:,.1f}"
    if kind == "cnt":  # a count: whole numbers plain, averages with one decimal
        return f"{v:,.0f}" if abs(v - round(v)) < 1e-9 else f"{v:,.1f}"
    return f"{v:,.0f}"


def rng(r):
    if r is None:
        return "-"
    lo, hi = r
    return f"{lo:.1f}%" if abs(hi - lo) < 0.05 else f"{lo:.1f}-{hi:.1f}%"


def settled(r):
    return r is not None and abs(r[1] - r[0]) < 0.05


def pct(new, old):
    if new is None or old is None:
        return "-"
    if old == 0:
        return "new" if new else "0%"
    return f"{(new - old) / old * 100:+.0f}%"


def pts(new, old):
    if not (settled(new) and settled(old)):
        return "-"
    return f"{new[0] - old[0]:+.1f} pts"


def table(head, rows):
    print("| " + " | ".join(head) + " |")
    print("|" + "---|" * len(head))
    for r in rows:
        print("| " + " | ".join(str(c) for c in r) + " |")
    print()


def groups(themes):
    """(title, [themes]) blocks: prospecting themes together, brand apart."""
    present = set(themes.values())
    pro = [t for t in PROSPECTING if t in present]
    out = [(t, [t]) for t in pro]
    if "brand" in present:
        out.append(("brand", ["brand"]))
    return out


def camps_of(themes, ths):
    return {c for c, t in themes.items() if t in ths}


# ---------- sections ----------

def scorecard(D, themes, periods, vs, scale=None, title_note=""):
    """One table per theme. periods: [(label, a, b)]; vs: [(i, j, label)] change of period i against j;
    scale: {period index: divisor} for an average period (counts and money divided, shares unchanged)."""
    scale = scale or {}
    s, cur, mc = D.s, D.s["currency"], D.mc
    for th, ths in groups(themes):
        camps = camps_of(themes, ths)
        T = []
        for i, (_, a, b) in enumerate(periods):
            t = D.tot(camps, a, b)
            k = scale.get(i, 1)
            if k != 1:
                for key in ("spend", "clicks", "impr", "counted", "crm_lead", "crm_sql", "deals", "pipe"):
                    t[key] = t[key] / k
                for key in ("lead", "nonlead"):
                    t[key] = {n: v / k for n, v in t[key].items()}
                t["lead_sum"] = None if t["lead_sum"] is None else t["lead_sum"] / k
            T.append(t)

        def low(n):
            return mc is not None and (n or 0) < mc

        rows = []

        def line(label, get, kind, share=False, lowcount=None, flag=None):
            cells = []
            for t in T:
                v = get(t)
                if share:
                    c = rng(v)
                    if flag and v is not None:
                        c += flag(*v)
                    cells.append(c)
                else:
                    c = f(v, kind)
                    if lowcount and v is not None and low(lowcount(t)):
                        c += f" (low volume, {f(lowcount(t), 'cnt')})"
                    cells.append(c)
            for i, j, _ in vs:
                a_, b_ = get(T[i]), get(T[j])
                cells.append(pts(a_, b_) if share else pct(a_, b_))
            rows.append([label] + cells)

        line(f"Spend {cur}", lambda t: t["spend"], "money2")
        line("Clicks", lambda t: t["clicks"], "n")
        line("Impressions", lambda t: t["impr"], "n")
        line("CTR", lambda t: div(t["clicks"], t["impr"], 100), "pct")
        line(f"Cost per click {cur}", lambda t: cost(t, t["clicks"]), "money2")
        for n in D.lead_names:
            line(f"{n} (Google, lead action)", lambda t, n=n: t["lead"].get(n, 0.0), "cnt")
            line(f"Cost per {n} {cur}", lambda t, n=n: cost(t, t["lead"].get(n, 0.0)), "money2",
                 lowcount=lambda t, n=n: t["lead"].get(n, 0.0))
        if D.leads is not None:
            line("Lead actions, sum (count only)", lambda t: t["lead_sum"], "cnt")
        line("Impression share", lambda t: t["vis"]["is"] if t["vis"] else None, None, True)
        line("Lost to rank", lambda t: t["vis"]["rank"] if t["vis"] else None, None, True)
        line("Lost to budget", lambda t: t["vis"]["bud"] if t["vis"] else None, None, True, flag=budget_flag)
        line("Top share", lambda t: t["vis"]["top"] if t["vis"] else None, None, True)
        rows.append(["Bigger loss"] + [t["vis"]["constraint"] if t["vis"] else "-" for t in T] + ["" for _ in vs])
        if D.crm is not None:
            line("CRM leads", lambda t: t["crm_lead"], "cnt")
            line("CRM SQLs (by date became SQL)", lambda t: t["crm_sql"], "cnt")
            line("Lead to SQL", lambda t: div(t["crm_sql"], t["crm_lead"], 100), "pct")
            line(f"Cost per CRM lead {cur}", lambda t: cost(t, t["crm_lead"]), "money2")
            line(f"Cost per SQL {cur}", lambda t: cost(t, t["crm_sql"]), "money2", lowcount=lambda t: t["crm_sql"])
            line(f"Pipeline created {cur}", lambda t: t["pipe"], "money0")
        print(f"### {'Brand (reported apart)' if th == 'brand' else th}: {', '.join(sorted(camps))}\n")
        table(["Metric"] + [p[0] for p in periods] + [v[2] for v in vs], rows)
    print("LOSING TO BUDGET = any confirmed loss, however small. A range like 0.0-10.0% is Google's '< 10%': it cannot "
          "confirm a loss. Impression share and lost to rank have no pass level: read them against the earlier periods."
          f"{' Low volume: under ' + f(mc, 'n') + ' (min_conversions).' if mc else ''}{title_note}\n")


def tracking(D, themes, a, b, by_day):
    print(f"## Tracking: which actions count, {a} to {b}\n")
    if not D.actions:
        print("INCOMPLETE: no conversion actions export.\n")
        return
    rows, bad = [], []
    for th, ths in groups(themes):
        t = D.tot(camps_of(themes, ths), a, b)
        non = ", ".join(f"{n} {v:,.0f}" for n, v in sorted(t["nonlead"].items()) if v) or "none"
        nonsum = sum(t["nonlead"].values())
        if nonsum:
            bad.append(th)
        rows.append([th, f(t["conv_file"], "n"), f(t["counted"], "n"),
                     f(t["lead_sum"], "n") if t["lead_sum"] is not None else "unknown", non, f(div(nonsum, t["counted"], 100), "pct")])
    table(["Theme", "Conversions (campaign file)", "Counted (actions file)", "Lead actions counted",
           "Non-lead actions counted", "Non-lead share of counted"], rows)
    if bad:
        print(f"CHECK TRACKING: a non-lead action counts as a conversion in {', '.join(bad)}. Google's Conversions "
              "column and any conversion bid strategy include it. Lead actions above leave it out.\n")
    else:
        print("Counted actions are all lead actions in this window.\n")
    if by_day:
        flips = []
        per = defaultdict(lambda: {"yes": [], "no": []})
        for x in D.actions:
            per[(x["campaign"], x["action"])]["yes" if x["counted"] else "no"].append(x["date"])
        for (c, n), v in sorted(per.items()):
            if v["yes"] and v["no"]:
                flips.append(f"{c} / {n}: counted {min(v['yes'])} to {max(v['yes'])}, not counted {min(v['no'])} to {max(v['no'])}")
        print("Counting changes in the file (an action counted on some days, not on others): "
              + ("none" if not flips else "\n- " + "\n- ".join(flips)) + "\n")
    cross = []
    for c in sorted(themes):
        t = D.tot({c}, a, b)
        if abs(t["conv_file"] - t["counted"]) > 0.5:
            cross.append(f"{c} {t['conv_file']:,.0f} vs {t['counted']:,.0f}")
    print(f"Cross-file check, Conversions in the campaign file = counted actions: "
          f"{'PASS' if not cross else 'FAIL (' + '; '.join(cross) + ')'}\n")


def crm_lane(D, themes, cur_p, prev_p, nojoin, last, monthly=False):
    """The last 4 weeks, the month or the window against the period before, by theme: the CRM is the judge."""
    s, cur = D.s, D.s["currency"]
    print(f"## The CRM is the judge, by theme: {cur_p[0]} to {cur_p[1]} vs {prev_p[0]} to {prev_p[1]}\n")
    print("Join: utm_campaign = campaign name. Leads by create date, SQLs by date became SQL, pipeline by deal create date.\n")
    if D.crm is None:
        print("INCOMPLETE: no crm-contacts*.csv - cost per SQL unknown.\n")
        return
    if last is None or last < cur_p[1]:
        print(f"INCOMPLETE: the last CRM contact was created {last}, before the end of this period {cur_p[1]}.\n")
    rows = []
    for th, ths in groups(themes):
        camps = camps_of(themes, ths)
        t, p = D.tot(camps, *cur_p), D.tot(camps, *prev_p)
        cps, cpp = cost(t, t["crm_sql"]), cost(p, p["crm_sql"])
        lowm = f" (low volume, {t['crm_sql']})" if D.mc is not None and t["crm_sql"] < D.mc else ""
        rows.append([th + (" (apart)" if th == "brand" else ""), f(t["spend"], "money2"), t["crm_lead"], t["crm_sql"],
                     f(div(t["crm_sql"], t["crm_lead"], 100), "pct"), f(cost(t, t["crm_lead"]), "money2"),
                     f(cps, "money2") + lowm, f(cpp, "money2"), pct(cps, cpp),
                     f(div(t["lead_sum"], t["crm_lead"]), "n1") if t["lead_sum"] is not None else "-",
                     t["deals"], f(t["pipe"], "money0")])
    table(["Theme", f"Spend {cur}", "CRM leads", "CRM SQLs", "Lead to SQL", "Cost per CRM lead", "Cost per SQL",
           "Cost per SQL, period before", "vs before", "Google lead actions per CRM lead", "Deals", f"Pipeline {cur}"], rows)
    nj = sum(1 for d in nojoin if cur_p[0] <= d <= cur_p[1])
    how = ("The newest leads of the month may not be SQLs yet: say how sure you are." if monthly else
           "Show the week next to this window and say how sure you are.")
    print(f"Target cost per SQL: {s['target_cost_per_sql']}. CRM contacts with source {s['crm_google']} whose utm_campaign "
          f"matches no Google campaign, same window: {nj}. SQLs come from clicks weeks earlier. {how}\n")


def by_campaign(D, themes, cur_p, prev_p, base_p, total_spend):
    cur = D.s["currency"]
    print(f"## By campaign: {cur_p[0]} to {cur_p[1]} vs {prev_p[0]} to {prev_p[1]}\n")
    for th, ths in groups(themes):
        rows = []
        for c in sorted(camps_of(themes, ths)):
            t, p, bse = D.tot({c}, *cur_p), D.tot({c}, *prev_p), D.tot({c}, *base_p)
            cells = [c, f(t["spend"], "money2"), pct(t["spend"], p["spend"])]
            for n in D.lead_names:
                cells += [f(t["lead"].get(n, 0), "n"), f(cost(t, t["lead"].get(n, 0)), "money2")]
            cells += [rng(t["vis"]["is"]) if t["vis"] else "-", rng(t["vis"]["rank"]) if t["vis"] else "-",
                      rng(t["vis"]["bud"]) if t["vis"] else "-", t["crm_lead"], t["crm_sql"]]
            why = moved_line("Campaign", c, t, p, bse, total_spend, D)
            rows.append(cells + [why or "-"])
        head = ["Campaign", f"Spend {cur}", "vs before"]
        for n in D.lead_names:
            head += [n, f"Cost per {n}"]
        head += ["Impression share", "Lost to rank", "Lost to budget", "CRM leads", "CRM SQLs", "Moved"]
        print(f"### {'Brand (reported apart)' if th == 'brand' else th}\n")
        table(head, rows)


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
    for n in D.lead_names:
        c, b = cost(t, t["lead"].get(n, 0)), cost(bse, bse["lead"].get(n, 0))
        lowm = " (low volume)" if t["lead"].get(n, 0) < mc else ""
        if c and b and c >= 2 * b:
            why.append(f"cost per {n} 2x baseline{lowm}")
        elif c and b and c <= b / 2:
            why.append(f"cost per {n} half its baseline{lowm}")
        x, y = t["lead"].get(n, 0), p["lead"].get(n, 0)
        if y and max(x, y) >= mc and abs(x - y) / y * 100 >= MOVED_RESULTS:
            why.append(f"{n} {(x - y) / y * 100:+.0f}%")
    if t["vis"] and p["vis"]:
        for key, label in (("is", "impression share"), ("rank", "lost to rank"), ("bud", "lost to budget")):
            if settled(t["vis"][key]) and settled(p["vis"][key]) and abs(t["vis"][key][0] - p["vis"][key][0]) >= MOVED_POINTS:
                why.append(f"{label} {t['vis'][key][0] - p['vis'][key][0]:+.1f} pts")
    if why:
        MOVED.append((dim, name, ", ".join(why)))
    return ", ".join(why)


def moved_themes(D, themes, cur_p, prev_p, base_p, total):
    for th, ths in groups(themes):
        camps = camps_of(themes, ths)
        moved_line("Theme", th, D.tot(camps, *cur_p), D.tot(camps, *prev_p), D.tot(camps, *base_p), total, D)


def print_moved(base_p):
    print("## Lines that moved\n")
    print(f"Moved = holds {MIN_SHARE}%+ of the period's Google spend, and spend changed {MOVED_SPEND}%+ vs the period "
          f"before, or new spend, or a lead action's cost 2x or half its baseline ({base_p[0]} to {base_p[1]}), or a "
          f"lead action changed {MOVED_RESULTS}%+ with enough volume, or impression share, lost to rank or lost to budget moved "
          f"{MOVED_POINTS}+ points (settled values only).\n")
    if not MOVED:
        print("- none\n")
    for dim, name, why in dict.fromkeys(MOVED):
        print(f"- {dim} {name}: {why}")
    print()


def search_terms(client_dir, end):
    print("## Search terms (quoted from the latest mine-search-terms read, not recomputed)\n")
    files = sorted(glob.glob(os.path.join(client_dir, "projects", "optimise", "search-terms-*.md")))
    files = [x for x in files if re.search(r"search-terms-\d{4}-\d\d-\d\d\.md$", x)]
    if not files:
        print("No mine-search-terms read yet. Top wasted search terms: run mine-search-terms.\n")
        return
    p = files[-1]
    pull = dt.date.fromisoformat(re.search(r"(\d{4}-\d\d-\d\d)\.md$", p).group(1))
    age = (end + dt.timedelta(1) - pull).days
    text = open(p, encoding="utf-8").read()
    m = re.search(r"^## 1\. TL;DR\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    print(f"Read: projects/optimise/{os.path.basename(p)} (data pull {pull}; this read's data ends {end}"
          f"{'; the search terms read is over 7 days older - run mine-search-terms for a fresh one' if age > 7 else ''}).\n")
    print(m.group(1).strip() if m else "(no TL;DR section found)")
    print()


# ---------- budget pacing (from report-meta, Google rows) ----------

def month_bounds(d):
    a = d.replace(day=1)
    b = (a + dt.timedelta(32)).replace(day=1) - dt.timedelta(1)
    return a, b


def load_budget(client_dir, month):
    name = f"budget_{month:%Y-%m}.csv"
    path = os.path.join(client_dir, "raw", "budget", name)
    if not os.path.exists(path):
        return None, None, name
    rows, total = [], None
    with open(path, encoding="utf-8-sig") as fh:
        for x in csv.DictReader(fh):
            if (x.get("Channel") or "").strip().lower() != "google":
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
    print(f"## Budget pacing, {ms:%B %Y}, data as of {asof} (day {gone} of {total_days}, {left} days left)\n")
    rows, sheet_total, name = load_budget(client_dir, ms)
    if rows is None:
        print(f"- INCOMPLETE: no raw/budget/{name}. Pacing needs the month's budget sheet saved as CSV.\n")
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
            pass
        else:
            first = min((r["date"] for r in in_range(camp, ms, asof) if r["campaign"] == c and r["spend"]), default=ms)
            proj = sp + last7.get(c, 0.0) / wdays * left
            if first > ms + dt.timedelta(2) and bud and PACE_LOW <= proj / bud * 100 <= PACE_HIGH:
                flag = f"on pace (started {first:%b %d}, lands within 10% of budget)"
        row(c, bud, sp, last7.get(c, 0.0), flag, brief_dates(c) if c in budgets and bud and sp and flag is None else None)
    row_sum = sum(b for _, b in rows if b)
    row("TOTAL", sheet_total if sheet_total is not None else row_sum, sum(spent.values()), sum(last7.values()), total=True)
    print("\nChecks:")
    if windows:
        print(f"- Paced over the campaign days inside the month, from the brief: {'; '.join(windows)}.")
    if sheet_total is None:
        print("- Sheet has no Google TOTAL row: total = the campaign rows added up.")
    else:
        ok = abs(row_sum - sheet_total) < 0.5
        print(f"- Google campaign rows add up to the Google TOTAL row: {'PASS' if ok else 'FAIL'} ({row_sum:,.0f} vs {sheet_total:,.0f})")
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
          f"+ the last {wdays} days' average x days left. Needed per day = (budget - spent) / days left. Google may spend "
          "up to 2x a daily budget on one day and balances over the month (Corey).")
    print(f"- Budgets read from raw/budget/{name}, Channel = Google. The sheet is never written to.\n")


def close_month(client_dir, camp, ms, me, cur):
    print(f"## Budget close, {ms:%B %Y}\n")
    rows, sheet_total, name = load_budget(client_dir, ms)
    if rows is None:
        print(f"- INCOMPLETE: no raw/budget/{name}.\n")
        return
    miss = coverage(camp, ms, me)
    if miss:
        print(f"- INCOMPLETE: {len(miss)} days of {ms:%B} are not in the file. The close below is partial.\n")
    idle = no_row(camp, ms, me)[1]
    if idle:
        print(f"- Note: {idle_note(idle)}.\n")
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
        print(f"\n- Google campaign rows add up to the Google TOTAL row: {'PASS' if ok else 'FAIL'} ({row_sum:,.0f} vs {sheet_total:,.0f})")
    nxt = me + dt.timedelta(1)
    nrows, _, nname = load_budget(client_dir, nxt)
    print(f"- Next month's sheet raw/budget/{nname}: {'found' if nrows is not None else 'NOT FOUND - type the approved budgets in before the first weekly read'}")
    print(f"- On plan = {PACE_LOW}-{PACE_HIGH}% of budget. Budgets read from raw/budget/{name}, Channel = Google.\n")


# ---------- header and check ----------

def header(s, files, days, notes, today, D):
    print(f"# Numbers from report_google.py (run {dt.datetime.now():%Y-%m-%d %H:%M})\n")
    print(f"Lead actions (each its own line, the sum a count only): {s['lead_actions']}. Currency {s['currency']}. "
          f"Time zone {s['timezone']}. Target cost per SQL {s['target_cost_per_sql']}, target cost per lead action "
          f"{s['target_cpa']}. Low volume under: {s['min_conversions']}. Themes from campaign_naming {s['campaign_naming']}; "
          "brand is reported apart, no account-wide row.\n")
    print("## Data coverage")
    yesterday = today - dt.timedelta(1)
    ds = sorted({r["date"] for r in days})
    if ds:
        print(f"- Campaign file: {os.path.basename(files['campaign'])}, {ds[0]} to {ds[-1]}"
              f"{'' if ds[-1] >= yesterday else f' (latest day is not yesterday {yesterday})'}, {len(days)} campaign-days")
    print(f"- Conversion actions file: {os.path.basename(files['actions']) if files['actions'] else 'MISSING'}"
          f"{', by day' if D.actions and files['by_day'] else ''}")
    if D.crm is not None:
        print(f"- CRM: {os.path.basename(files['crm'])}, last contact created {files['crm_last']}"
              f"{', deals file ' + os.path.basename(files['deals']) if files['deals'] else ', no deals file'}")
    else:
        print("- CRM: no crm-contacts*.csv - INCOMPLETE")
    idle = no_row(days, ds[0], ds[-1])[1] if ds else []
    if idle:
        print(f"- Note: {idle_note(idle)}")
    for n in dict.fromkeys(notes):
        print(f"- Note: {n}")
    print()


def file_check(days, actions):
    print("## File check")
    keys = defaultdict(int)
    for r in days:
        keys[(r["date"], r["campaign"])] += 1
    dup = sum(1 for v in keys.values() if v > 1)
    ds = sorted({r["date"] for r in days})
    gaps, idle = no_row(days, ds[0], ds[-1]) if ds else ([], [])
    camps = sorted({r["campaign"] for r in days})
    print(f"- day and campaign combinations that appear more than once: {dup}")
    print(f"- days with no row between {ds[0] if ds else '-'} and {ds[-1] if ds else '-'}: {len(gaps) + len(idle)}"
          + (f" ({len(gaps)} missing, {len(idle)} with no campaign running)" if idle else ""))
    for c in camps:
        cd = sorted({r["date"] for r in days if r["campaign"] == c})
        print(f"- {c}: {cd[0]} to {cd[-1]}, {len(cd)} days")
    if actions:
        ad = sorted({x["date"] for x in actions})
        print(f"- conversion actions: {ad[0]} to {ad[-1]}")
    print(f"- Result: {'PASS' if not dup and ds else 'FAIL'}\n")


def last_full_week(today):
    end = today - dt.timedelta(today.weekday() + 1)
    return end - dt.timedelta(6), end


# ---------- main ----------

def split_weeks(D, camps, weeks, label):
    """Google lead actions against CRM leads, week by week. A week splits when the gap is 3+ and one side is
    under half the other: Google missed or double-counted leads that week, or the CRM did."""
    if D.leads is None or D.crm is None:
        print(f"{label}: Google lead actions against CRM leads by week - unknown (lead actions or CRM missing).\n")
        return
    parts, split = [], []
    for w0, w1 in weeks:
        t = D.tot(camps, w0, w1)
        g, c = t["lead_sum"], t["crm_lead"]
        days = (w1 - w0).days + 1
        tag = f"wk {w0}" + (f" ({days} days)" if days != 7 else "")
        parts.append(f"{tag} {g:,.0f}/{c}")
        if abs(g - c) >= 3 and min(g, c) < max(g, c) / 2:
            split.append(f"{tag}: Google {g:,.0f} against CRM {c}")
    print(f"{label}: Google lead actions / CRM leads by week: " + ", ".join(parts) + ".")
    if split:
        print("SPLIT: " + "; ".join(split) + ". Check the Google tag and the form for that week before reading "
              "Google's conversions or cost per lead action for it.\n")
    else:
        print("No week splits (a split is a gap of 3+ with one side under half the other).\n")


def by_adgroup(client_dir, campaign, cur):
    """Custom --by adgroup: one campaign's ad groups from the keyword export (its whole window)."""
    path = newest(client_dir, GOOGLE, "google-keyword*.csv")
    print(f"## By ad group: campaign {campaign}, from the keyword export\n")
    if not path:
        print("INCOMPLETE: no google-keyword*.csv in raw/performance/google.\n")
        return
    _, window, rows = read_google(path)
    rows = [r for r in rows if r.get("Campaign") == campaign]
    print(f"File {os.path.basename(path)}, window {window}. The keyword export is one total per keyword for its whole "
          "window, not by day: these numbers cover the campaign's days inside that window, not --start/--end. "
          "Conversions are Google's Conversions column (every counted action): lead actions only when the tracking "
          "section above shows no non-lead action counted for this campaign. Quality Score and its parts are "
          "Google's at the end of the window.\n")
    if not rows:
        print("No keyword rows for this campaign.\n")
        return
    groups = {}
    for r in rows:
        groups.setdefault(r.get("Ad group", ""), []).append(r)
    out, tot = [], {"spend": 0.0, "clicks": 0.0, "impr": 0.0, "conv": 0.0}
    for ag in sorted(groups, key=lambda g: -sum(num(r.get("Cost")) for r in groups[g])):
        g = groups[ag]
        sp, cl, im, cv = (sum(num(r.get(c)) for r in g) for c in ("Cost", "Clicks", "Impr.", "Conversions"))
        for k, v in zip(("spend", "clicks", "impr", "conv"), (sp, cl, im, cv)):
            tot[k] += v
        rated = [r for r in g if val(r.get("Quality Score"))[0] is not None]
        under = sum(val(r.get("Quality Score"))[0] < 7 for r in rated)
        lp = {k: sum((r.get("Landing page exp.") or "").lower() == k for r in g)
              for k in ("above average", "average", "below average")}
        out.append([ag, len(g), f(sp, "money2"), f(cl, "n"), f(im, "n"), f(div(cl, im, 100), "pct"), f(cv, "cnt"),
                    f(div(sp, cv), "money2") + (f" (low volume, {cv:g})" if 0 < cv < 10 else ""),
                    f"{under} of {len(rated)}", f"{lp['above average']} / {lp['average']} / {lp['below average']}"])
    out.append(["Total", len(rows), f(tot["spend"], "money2"), f(tot["clicks"], "n"), f(tot["impr"], "n"),
                f(div(tot["clicks"], tot["impr"], 100), "pct"), f(tot["conv"], "cnt"),
                f(div(tot["spend"], tot["conv"]), "money2"), "", ""])
    table(["Ad group", "Keywords", f"Spend {cur}", "Clicks", "Impressions", "CTR", "Conversions (Google)",
           "Cost per conversion", "Quality Score under 7 (of rated)", "Landing page exp. above / average / below"], out)
    print("Low volume: under 10 conversions. Check: the Total spend equals the campaign's spend in the campaign file "
          "over the same days.\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("client_dir")
    ap.add_argument("read", choices=["weekly", "monthly", "custom", "check"])
    ap.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    ap.add_argument("--start", type=dt.date.fromisoformat)
    ap.add_argument("--end", type=dt.date.fromisoformat)
    ap.add_argument("--campaign", help="custom only: one campaign, by its exact name")
    ap.add_argument("--by", choices=["adgroup"], help="custom with --campaign only: add the ad group table (keyword export)")
    a = ap.parse_args()
    if a.by and not (a.read == "custom" and a.campaign):
        sys.exit("--by adgroup needs custom and --campaign")
    d = a.client_dir
    s, notes = load_settings(d)
    cur = s["currency"]

    cpath = newest(d, GOOGLE, "google-campaign-daily*.csv")
    if not cpath:
        sys.exit("No google-campaign-daily*.csv in raw/performance/google. Give the export instructions in SKILL.md and stop.")
    days, themes = load_campaign_days(cpath, s, notes)
    apath = newest(d, GOOGLE, "google-conversion-actions*.csv")
    actions, by_day = load_actions(apath, s, notes)
    crm, last, nojoin, dpath = load_crm(d, s, set(themes))
    leads = None if s["lead_actions"] in ("", "unknown") else [x.strip().lower() for x in s["lead_actions"].split(",")]
    D = Data(days, actions, crm, leads, s)
    files = {"campaign": cpath, "actions": apath, "by_day": by_day, "crm": newest(d, "raw/crm", "crm-contacts*.csv"),
             "crm_last": last, "deals": dpath}
    header(s, files, days, notes, a.today, D)
    if not days:
        sys.exit("no campaign-day rows")
    first, lastday = min(r["date"] for r in days), max(r["date"] for r in days)
    nojoin = nojoin or []

    if a.read == "check":
        file_check(days, actions)
        tracking(D, themes, first, lastday, by_day)

    elif a.read == "weekly":
        if not by_day:
            print("INCOMPLETE: lead actions by week need the conversion actions export by day.\n")
        ws, we = last_full_week(a.today)
        ps, pe = ws - dt.timedelta(7), we - dt.timedelta(7)
        n = int(s["trend_weeks"])
        avg_p = (ps - dt.timedelta(28), ps - dt.timedelta(1))
        base_p = (ws - dt.timedelta(7 * n), ps - dt.timedelta(1))
        if we > lastday:
            print(f"INCOMPLETE: the week ends {we}, the data ends {lastday}.\n")
        if avg_p[0] < first:
            print(f"Note: the 4-week average starts {avg_p[0]}, before the data ({first}): it is short.\n")
        file_check(days, actions)
        tracking(D, themes, ws, we, by_day)
        print(f"## Scorecard by theme: last full week {ws} to {we} vs week before {ps} to {pe}\n")
        print(f"4-wk avg = average week of {avg_p[0]} to {avg_p[1]} (the 4 weeks before the week before); visibility "
              "on the 4-wk avg is the 4 weeks pooled, not an average of weeks.\n")
        scorecard(D, themes, [("Last week", ws, we), ("Week before", ps, pe), ("4-wk avg", *avg_p)],
                  [(0, 1, "vs week before"), (0, 2, "vs 4-wk avg")], scale={2: 4})
        four = (we - dt.timedelta(27), we)
        crm_lane(D, themes, four, (four[0] - dt.timedelta(28), four[0] - dt.timedelta(1)), nojoin, last)
        print(f"## Weekly trend, last {n} full weeks (Mon-Sun), by theme\n")
        weeks = [(we - dt.timedelta(7 * i + 6), we - dt.timedelta(7 * i)) for i in range(n - 1, -1, -1)]
        for th, ths in groups(themes):
            camps = camps_of(themes, ths)
            rows = []
            for w0, w1 in weeks:
                t = D.tot(camps, w0, w1)
                rows.append([f"wk {w0}", f(t["spend"], "money2")] + [f(t["lead"].get(x, 0), "n") for x in D.lead_names]
                            + [rng(t["vis"]["is"]) if t["vis"] else "-", rng(t["vis"]["rank"]) if t["vis"] else "-",
                               t["crm_lead"], t["crm_sql"], f(cost(t, t["crm_sql"]), "money2")])
            print(f"### {'Brand (reported apart)' if th == 'brand' else th}\n")
            table(["Week", f"Spend {cur}"] + D.lead_names + ["Impression share", "Lost to rank", "CRM leads",
                                                              "CRM SQLs", "Cost per SQL"], rows)
            split_weeks(D, camps, weeks, "Brand" if th == "brand" else th)
        total = sum(r["spend"] for r in in_range(days, ws, we))
        moved_themes(D, themes, (ws, we), (ps, pe), base_p, total)
        by_campaign(D, themes, (ws, we), (ps, pe), base_p, total)
        print_moved(base_p)
        pacing(d, days, lastday, cur)
        search_terms(d, we)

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
        file_check(days, actions)
        tracking(D, themes, ms, me, by_day)
        print(f"## Scorecard by theme: {ms:%B %Y} vs {ps:%B %Y}, {len(months)}-month trend\n")
        scorecard(D, themes, [(f"{m0:%b %Y}", m0, m1) for m0, m1 in months],
                  [(len(months) - 1, len(months) - 2, "vs month before")] if len(months) > 1 else [])
        crm_lane(D, themes, (ms, me), (ps, pe), nojoin, last, monthly=True)
        total = sum(r["spend"] for r in in_range(days, ms, me))
        moved_themes(D, themes, (ms, me), (ps, pe), base_p, total)
        by_campaign(D, themes, (ms, me), (ps, pe), base_p, total)
        print_moved(base_p)
        close_month(d, days, ms, me, cur)
        search_terms(d, me)

    else:
        if not (a.start and a.end):
            sys.exit("custom needs --start and --end")
        if a.campaign:
            if a.campaign not in themes:
                sys.exit(f"no campaign named '{a.campaign}' in the file")
            themes = {a.campaign: themes[a.campaign]}
        miss, idle = no_row(days, a.start, a.end)
        n_days = (a.end - a.start).days + 1
        prev = (a.start - dt.timedelta(n_days), a.start - dt.timedelta(1))
        print(f"## Custom read: {a.start} to {a.end}{', campaign ' + a.campaign + ' only' if a.campaign else ''}"
              f"{' - INCOMPLETE: ' + str(len(miss)) + ' days have no row' if miss else ''}\n")
        if idle:
            print(f"Note: {idle_note(idle)}.\n")
        tracking(D, themes, a.start, a.end, by_day)
        print(f"## Scorecard by theme: {a.start} to {a.end} vs the same number of days before ({prev[0]} to {prev[1]})\n")
        note = "" if prev[0] >= first else f" The period before starts before the data ({first}): it is short."
        scorecard(D, themes, [("Window", a.start, a.end), ("Period before", *prev)], [(0, 1, "vs before")], title_note=note)
        crm_lane(D, themes, (a.start, a.end), prev, nojoin, last)
        total = sum(r["spend"] for r in in_range(days, a.start, a.end))
        by_campaign(D, themes, (a.start, a.end), prev, prev, total)
        print(f"## Google against the CRM, week by week, {a.start} to {a.end}\n")
        cw, x = [], a.start
        while x <= a.end:
            cw.append((x, min(x + dt.timedelta(6), a.end)))
            x += dt.timedelta(7)
        for th, ths in groups(themes):
            split_weeks(D, camps_of(themes, ths), cw, "Brand" if th == "brand" else th)
        if a.by == "adgroup":
            by_adgroup(d, a.campaign, cur)


if __name__ == "__main__":
    main()
