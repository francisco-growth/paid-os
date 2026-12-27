"""audit-linkedin: every number for the LinkedIn Ads account audit.

Claude reads the output and writes the audit; it never computes a number.
Stdlib only, one file, called by path:

  python -I <plugin>/skills/audit-linkedin/scripts/audit_linkedin.py <client_dir>
  python -I .../audit_linkedin.py <client_dir> --pull-date 2026-10-26

Method: Ivan Falco's linkedin-ads audit (35 points, Essential / Preferred /
Optional, his common findings, penetration and fatigue rules), copied whole in
references/original-falco (MIT + Commons Clause). On top:
our own rule that each ad set is judged on its own objective over several
weeks, Rebecca Rae Barton (form leads reach the CRM), the CRM as
the judge. LinkedIn's current names: campaign > ad set > ad.

Reads, from <client_dir>:
  raw/performance/linkedin/linkedin-ad-performance-daily*.csv  (ad by day, campaign and ad set on every row)
  raw/performance/linkedin/linkedin-adset-reach-30d*.csv, -60d*.csv (reach, average frequency)
  raw/performance/linkedin/linkedin-demographics-<facet>*.csv  (who LinkedIn reached, by campaign)
  raw/crm/crm-contacts*.csv, crm-deals*.csv
  raw/budget/budget_YYYY-MM.csv                                (LinkedIn rows)
  wiki/linkedin.md "Report settings", wiki/context.md "Reporting"

Export format (not confirmed against a real account): UTF-16 tab or UTF-8
comma, report rows above the column names. The reader finds the column row by
its known first column and skips everything above it. LinkedIn's demographics
are approximate and hide small values: shares are of what is shown.
"""

import argparse
import csv
import datetime as dt
import glob
import os
import re
from collections import defaultdict

# ---------- bars (each named by its source) ----------

# Audience size for a cold ad set (15k from Falco, 50k from LinkedIn's help page): under 15k fails, under 50k warns.
AUD_FAIL, AUD_WARN = 15000, 50000
# Falco, penetration: 30-day under 25% or 60-day under 40% = raise budget; 35%+ healthy.
PEN_30, PEN_60, PEN_HEALTHY = 25.0, 40.0, 35.0
# Falco 2.4: 10+ results a week per ad set (min_results_week in linkedin.md overrides).
MIN_RESULTS_WEEK = 10
# Falco, creative-strategy: CTR down 2+ consecutive weeks = fatigue; frequency over 3 a week = rotate (support only).
FATIGUE_WEEKS = 2
# paid-os guard against weekly noise (not Falco's): each of the last 2 weeks' CTR at least 20% under the 4 weeks before.
FATIGUE_DROP = 20.0
# paid-os rule: the last 2 weeks 20%+ under the 4 weeks before them, each week on its
# own (2 bad weeks in a row); per ad set and per ad (fatigue_read). Under 6 weeks of data = too young.
FATIGUE_MIN_WEEKS = 6
FATIGUE_MIN_CLICKS = 30
RULE_TEXT = ('fatigue = the last 2 weeks {d:.0f}%+ under the 4 weeks before them AND each of those 2 weeks {d:.0f}%+ under the 4 before (2 bad weeks in a row) AND a change {d:.0f}+ points worse than the rest of the account over the same weeks; when the rest of the account also fell {d:.0f}%+ and the line is not clear of it = account-wide drop (season or market), not fatigue; otherwise one or both signals = watch; under {m} weeks of data = too young; per ad, under {c} clicks a week in the 4 weeks before the last 2, the drop and gap still print, marked direction only, too few clicks to call (named, never a FIX on its own). Read per ad set and per ad.').format(d=FATIGUE_DROP, m=FATIGUE_MIN_WEEKS, c=FATIGUE_MIN_CLICKS)
FREQ_WEEK_MAX = 3.0
# Falco 4.12: ads launched 3+ months ago. 4.7: at least 4 active ads.
AD_AGE_DAYS = 90
MIN_ADS = 4
# Small counts: under 20 leads on either side a gap is direction only, no break date.
SMALL_COUNT = 20
# Falco benchmarks, cold CTR to landing page 0.30-0.55%, form fill rate above 8% (context lines).
FORM_FILL_MIN = 8.0

SMALL_SIZES = {"1", "2-10", "11-50"}
LARGE_SIZES = {"501-1,000", "1,001-5,000", "5,001-10,000", "10,001+", "501-1000", "1001-5000", "5001-10000"}
LOW_SENIORITY = {"entry", "training", "unpaid"}

EUROPE = {
    "albania", "andorra", "austria", "belgium", "bosnia and herzegovina", "bulgaria", "croatia", "cyprus",
    "czechia", "czech republic", "denmark", "estonia", "finland", "france", "germany", "greece", "hungary",
    "iceland", "ireland", "italy", "kosovo", "latvia", "liechtenstein", "lithuania", "luxembourg", "malta",
    "moldova", "monaco", "montenegro", "netherlands", "north macedonia", "norway", "poland", "portugal",
    "romania", "san marino", "serbia", "slovakia", "slovenia", "spain", "sweden", "switzerland",
    "united kingdom", "ukraine",
}

LI = "raw/performance/linkedin"


# ---------- load ----------

def read_section(path, heading):
    if not os.path.exists(path):
        return {}
    text = open(path, encoding="utf-8").read()
    m = re.search(r"^##\s*(?:\d+\.\s*)?" + heading + r"\b[^\n]*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    return dict(re.findall(r"^-\s*([a-z_]+):\s*(.+?)\s*$", m.group(1), re.M)) if m else {}


def load_settings(client_dir):
    s = {"currency": "EUR", "campaign_naming": "unknown", "target_cost_per_sql": "unknown", "target_cpl": "unknown",
         "target_market": "unknown", "crm_linkedin": "Paid Social / LinkedIn", "min_results_week": str(MIN_RESULTS_WEEK),
         "audience_sizes": "", "lead_forms": "", "icp_employees": "unknown",
         "crm_created": "Create Date", "crm_sql_date": "Became a Sales Qualified Lead Date",
         "crm_mql_date": "Became a Marketing Qualified Lead Date", "crm_campaign": "utm_campaign",
         "crm_source": "Original Traffic Source", "crm_source_detail": "Original Traffic Source Drill-Down 1",
         "crm_deal_amount": "Amount", "crm_employees": "Number of Employees", "crm_first_conversion": "First Conversion"}
    s.update(read_section(os.path.join(client_dir, "wiki", "context.md"), "Reporting"))
    p = os.path.join(client_dir, "wiki", "linkedin.md")
    notes = []
    if not os.path.exists(p):
        notes.append("no wiki/linkedin.md - Report settings unknown, run update-client-context first")
    s.update(read_section(p, "Report settings"))
    sizes = {}
    for part in s["audience_sizes"].split(";"):
        m = re.match(r"\s*(\S+)\s+([\d,]+)\s*$", part)
        if m:
            sizes[m.group(1)] = int(m.group(2).replace(",", ""))
    s["sizes"] = sizes
    return s, notes


def newest(client_dir, pattern):
    files = glob.glob(os.path.join(client_dir, LI, pattern))
    return max(files, key=os.path.getmtime) if files else None


def read_export(path, first_cols):
    """(meta lines, rows). UTF-16 or UTF-8; tab or comma; skips report rows above the column names."""
    raw = open(path, "rb").read()
    enc = "utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    lines = raw.decode(enc).splitlines()
    for i, line in enumerate(lines):
        delim = "\t" if "\t" in line else ","
        cells = [c.strip().strip('"') for c in line.split(delim)]
        if cells and cells[0] in first_cols:
            rows = []
            for r in csv.DictReader(lines[i:], delimiter=delim):
                first = (r.get(cells[0]) or "").strip()
                if not first or first.lower().startswith("total"):
                    continue
                rows.append({k.strip(): (v or "").strip() for k, v in r.items() if k})
            return lines[:i], rows
    raise SystemExit(f"STOP: no column row starting with {first_cols} in {path}")


def num(v):
    v = (v or "").replace(",", "").replace("%", "").strip()
    try:
        return float(v)
    except ValueError:
        return 0.0


def day(v):
    v = (v or "").strip()
    for f in ("%m/%d/%Y", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(v[:10], f).date()
        except ValueError:
            pass
    return None


def load_ads(path):
    """(report rows above the columns, one dict per day and ad). Also read by report-linkedin and analyse-creative."""
    head, rows = read_export(path, {"Start Date (in UTC)"})
    out = []
    for r in rows:
        d = day(r["Start Date (in UTC)"])
        if d:
            out.append({"date": d, "campaign": r["Campaign Name"], "adset": r["Ad Set Name"], "ad": r["Ad Name"],
                        "obj": r.get("Ad Set Objective", "").strip(), "spend": num(r.get("Spent")),
                        "impr": num(r.get("Impressions")), "clicks": num(r.get("Clicks")),
                        "lpc": num(r.get("Landing Page Clicks")), "opens": num(r.get("Lead Form Opens")),
                        "leads": num(r.get("Leads")), "conv": num(r.get("Conversions"))})
    return head, out


# ---------- format ----------

def money(v, cur):
    return "-" if v is None else f"{cur} {v:,.2f}"


def pct(v, d=1):
    return "-" if v is None else f"{v:.{d}f}%"


def fatigue_read(weekly, rest=None, per_ad=False):
    """paid-os fatigue rule.
    weekly and rest = [(impressions, clicks)] per full Mon-Sun week, same weeks; rest = the rest of the account (every
    other ad set, or every other ad). Leading weeks with no impressions are dropped (from both), so an item is read from
    its own first week.
    - Drop: the last 2 weeks together 20%+ under the 4 weeks before them .
      Held: each of the last 2 weeks 20%+ under those 4, 2 bad weeks in a row (one noisy week cannot trigger it; a plateau at a floor still counts).
    - Clear of the account: the item's change is 20+ points worse than the rest of the account's over the same weeks.
    - Both signals and clear = fatigue. Both or one signal while the rest of the account also fell 20%+ and the item is
      not clear of it = account-wide drop (season or market), not fatigue. Otherwise one or both signals = watch.
    - Under FATIGUE_MIN_WEEKS weeks of data = too young. Per ad, under FATIGUE_MIN_CLICKS clicks a week in the 4 weeks
      before the last 2: the drop and gap still print, the read is marked "direction only, too few clicks to
      call" with the signals it would have given. It can be named in a read, never a FIX call on its own."""
    w, r = list(weekly), list(rest) if rest is not None else None
    while w and not w[0][0]:
        w.pop(0)
        if r:
            r.pop(0)

    def rate(xs):
        i = sum(x[0] for x in xs)
        return 100.0 * sum(x[1] for x in xs) / i if i else None

    def chg_(xs):
        a, b = rate(xs[-6:-2]), rate(xs[-2:])
        return (b - a) / a * 100 if a and b is not None else None

    ctr = [rate([x]) for x in w]
    streak = 0
    for i in range(len(ctr) - 1, 0, -1):
        if ctr[i] is not None and ctr[i - 1] is not None and ctr[i] < ctr[i - 1]:
            streak += 1
        else:
            break
    f4, l4 = rate(w[-6:-2]), rate(w[-2:])   # f4 = the 4 weeks before the last 2; l4 = the last 2 weeks
    change = chg_(w)
    rest_change = chg_(r) if r else None
    gap = change - rest_change if change is not None and rest_change is not None else None
    clicks4 = sum(x[1] for x in w[-6:-2]) / len(w[-6:-2]) if w[-6:-2] else 0
    out = {"weeks": len(w), "streak": streak, "f4": f4, "l4": l4, "change": change, "last2": ctr[-2:],
           "rest_change": rest_change, "gap": gap, "clicks4": clicks4}
    if len(w) < FATIGUE_MIN_WEEKS:
        out["read"] = f"too young ({len(w)} weeks of data, needs {FATIGUE_MIN_WEEKS})"
        return out
    bar = f4 * (1 - FATIGUE_DROP / 100) if f4 else None
    drop = change is not None and change <= -FATIGUE_DROP
    held = bar is not None and all(x is not None and x <= bar for x in ctr[-2:])
    clear = gap is None or gap <= -FATIGUE_DROP
    acct = rest_change is not None and rest_change <= -FATIGUE_DROP and not clear
    if (drop or held) and acct:
        out["read"] = "account-wide drop (season or market), not fatigue"
    elif drop and held and clear:
        out["read"] = "fatigue"
    elif drop and held:
        out["read"] = "watch (drop not 20 points clear of the account)"
    elif drop or held:
        out["read"] = "watch (one signal)"
    else:
        out["read"] = "no fatigue signal"
    if per_ad and clicks4 < FATIGUE_MIN_CLICKS:
        out["small"] = True
        out["read"] = (f"direction only, too few clicks to call ({clicks4:.0f} a week, needs {FATIGUE_MIN_CLICKS}; "
                       f"signals: {out['read']})")
    return out

def div(a, b, k=1.0):
    return None if not b else a / b * k


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    print("\n".join(out) + "\n")


def blank():
    return defaultdict(float)


def add(t, r):
    for k_out, k_in in (("cost", "Spent"), ("impr", "Impressions"), ("clicks", "Clicks"), ("lpc", "Landing Page Clicks"),
                        ("opens", "Lead Form Opens"), ("leads", "Leads"), ("conv", "Conversions")):
        t[k_out] += num(r.get(k_in))


def week_start(d):
    return d - dt.timedelta(days=d.weekday())


# ---------- sections ----------

def overview(rows, cur, t0, t1):
    print(f"## 1. Structure and spend ({t0} to {t1}, ad performance by day)\n")
    camp, aset, ad = defaultdict(blank), defaultdict(blank), defaultdict(blank)
    meta = {}
    for r in rows:
        c, a, n = r["Campaign Name"], r["Ad Set Name"], r["Ad Name"]
        add(camp[c], r)
        add(aset[a], r)
        add(ad[n], r)
        meta[a] = (c, r.get("Ad Set Objective", ""))
        meta[n] = (c, a)
    print("Each ad set judged on its own objective. Leads = LinkedIn's Lead Gen Form count; "
          "Conversions = website conversions tracked by the Insight Tag.\n")
    out = []
    for a, t in sorted(aset.items(), key=lambda kv: -kv[1]["cost"]):
        out.append([meta[a][0], a, meta[a][1], money(t["cost"], cur), f"{t['impr']:,.0f}", f"{t['clicks']:,.0f}",
                    pct(div(t["clicks"], t["impr"], 100), 2), money(div(t["cost"], t["clicks"]), cur),
                    money(div(t["cost"], t["impr"], 1000), cur), f"{t['lpc']:,.0f}", f"{t['opens']:,.0f}",
                    f"{t['leads']:,.0f}", pct(div(t["leads"], t["opens"], 100)), money(div(t["cost"], t["leads"]), cur),
                    f"{t['conv']:,.0f}"])
    table(["Campaign", "Ad set", "Objective", "Spend", "Impressions", "Clicks", "CTR", "CPC", "CPM", "Landing page clicks",
           "Form opens", "Leads (LinkedIn)", "Form completion", "Cost per lead (LinkedIn)", "Website conversions"], out)
    tot = blank()
    for t in camp.values():
        for k, v in t.items():
            tot[k] += v
    print(f"Account: {money(tot['cost'], cur)} spend, {tot['impr']:,.0f} impressions, {tot['leads']:,.0f} LinkedIn leads, "
          f"{tot['conv']:,.0f} website conversions, {len(camp)} campaigns, {len(aset)} ad sets, {len(ad)} ads.\n")
    return camp, aset, ad, meta


def volume(rows, aset, s, weeks):
    print(f"## 2. Results a week per ad set (Falco 2.4: 10+ a week; min_results_week = {s['min_results_week']}; "
          f"full Mon-Sun weeks only)\n")
    bar = float(s["min_results_week"])
    wk = defaultdict(lambda: defaultdict(float))
    for r in rows:
        d = day(r["Start Date (in UTC)"])
        res = num(r.get("Leads")) + num(r.get("Conversions"))
        wk[r["Ad Set Name"]][week_start(d)] += res
    out = []
    for a in sorted(aset, key=lambda x: -aset[x]["cost"]):
        vals = [wk[a].get(w, 0.0) for w in weeks]
        last4 = vals[-4:]
        avg_all, avg4 = div(sum(vals), len(vals)), div(sum(last4), len(last4))
        under = sum(1 for v in vals if v < bar)
        st = "pass" if avg4 is not None and avg4 >= bar else "warn"
        out.append([a, f"{avg_all:.1f}", f"{avg4:.1f}", f"{under} of {len(vals)}", st])
    table(["Ad set", "Results a week (all full weeks)", "Last 4 weeks", f"Weeks under {bar:.0f}", "Status"], out)


def crm_section(client_dir, s, camp, cur, t0, t1):
    print("## 3. Tracking and the CRM (join: utm_campaign = campaign name; leads by create date, "
          "SQLs by date became SQL, pipeline by deal create date)\n")
    cpath = sorted(glob.glob(os.path.join(client_dir, "raw/crm", "crm-contacts*.csv")))
    dpath = sorted(glob.glob(os.path.join(client_dir, "raw/crm", "crm-deals*.csv")))
    if not cpath:
        print("INCOMPLETE: no crm-contacts*.csv - T1 and S4 unknown.\n")
        return None
    src_set = {x.strip().lower() for x in s["crm_linkedin"].split(",")}
    icp = None
    m = re.match(r"\s*(\d+)\s*-\s*(\d+)", s.get("icp_employees", ""))
    if m:
        icp = (int(m.group(1)), int(m.group(2)))
    out = {k: defaultdict(float) for k in camp}
    forms = {k: defaultdict(int) for k in camp}
    by_month = defaultdict(lambda: defaultdict(float))
    no_join, last = 0, None
    for x in csv.DictReader(open(cpath[-1], encoding="utf-8-sig")):
        created = day(x.get(s["crm_created"]))
        if created and (last is None or created > last):
            last = created
        c = (x.get(s["crm_campaign"]) or "").strip()
        src = f"{(x.get(s['crm_source']) or '').strip()} / {(x.get(s['crm_source_detail']) or '').strip()}".lower()
        if c not in out:
            if src in src_set and created and t0 <= created <= t1:
                no_join += 1
            continue
        if created and t0 <= created <= t1:
            out[c]["lead"] += 1
            by_month[(c, created.strftime("%Y-%m"))]["crm"] += 1
            forms[c][(x.get(s["crm_first_conversion"]) or "").strip()] += 1
            emp = num(x.get(s["crm_employees"])) if (x.get(s["crm_employees"]) or "").strip() else None
            if emp is None:
                out[c]["emp_unknown"] += 1
            elif icp and icp[0] <= emp <= icp[1]:
                out[c]["icp"] += 1
            elif icp and emp < icp[0]:
                out[c]["small"] += 1
            else:
                out[c]["large"] += 1
        q = day(x.get(s["crm_mql_date"]))
        if q and t0 <= q <= t1:
            out[c]["mql"] += 1
        q = day(x.get(s["crm_sql_date"]))
        if q and t0 <= q <= t1:
            out[c]["sql"] += 1
    if dpath:
        for x in csv.DictReader(open(dpath[-1], encoding="utf-8-sig")):
            c = (x.get(s["crm_campaign"]) or "").strip()
            d = day(x.get(s["crm_created"]))
            if c in out and d and t0 <= d <= t1:
                out[c]["deals"] += 1
                out[c]["pipe"] += num(x.get(s["crm_deal_amount"]))
    if last and last < t1:
        print(f"INCOMPLETE: CRM file ends {last}, before the window end {t1}.\n")
    print("T1 - LinkedIn's Lead Gen Form leads against the leads the CRM received from the same campaign:\n")
    rows = []
    for c, t in sorted(camp.items(), key=lambda kv: -kv[1]["cost"]):
        o = out[c]
        rows.append([c, f"{t['leads']:.0f}", f"{t['conv']:.0f}", f"{o['lead']:.0f}", f"{t['leads'] - o['lead']:+.0f}",
                     pct(div(t["leads"] - o["lead"], o["lead"], 100)), f"{div(t['leads'], o['lead']) or 0:.2f}"])
    table(["Campaign", "LinkedIn leads", "LinkedIn website conversions", "CRM leads", "Gap (LinkedIn - CRM)",
           "LinkedIn over CRM", "LinkedIn leads per CRM lead"], rows)
    return out, forms, by_month, no_join


def crm_by_month(rows, by_month, camp):
    print(f"T1 by month (is the gap steady or did it start on a date?). Small counts: under "
          f"{SMALL_COUNT} leads on either side a month is direction only - read the counts, no percentage, no break "
          "date; the gap is judged on the whole window above.\n")
    li = defaultdict(float)
    for r in rows:
        li[(r["Campaign Name"], day(r["Start Date (in UTC)"]).strftime("%Y-%m"))] += num(r.get("Leads"))
    out, small = [], 0
    for c in sorted(camp, key=lambda x: -camp[x]["cost"]):
        for mth in sorted({k[1] for k in li if k[0] == c}):
            a, b = li[(c, mth)], by_month[(c, mth)]["crm"]
            if min(a, b) < SMALL_COUNT:
                small += 1
            out.append([c, mth, f"{a:.0f}", f"{b:.0f}",
                        "direction only" if min(a, b) < SMALL_COUNT else pct(div(a - b, b, 100))])
    table(["Campaign", "Month", "LinkedIn leads", "CRM leads", "LinkedIn over CRM"], out)
    if small:
        print(f"{small} of {len(out)} months hold under {SMALL_COUNT} leads on a side: no break date can be read from "
              "them. A break needs months of 20+ leads each side, or a week where one side drops to zero.\n")


def crm_judge(out, forms, no_join, camp, s, cur):
    print("S4 - the CRM is the judge (cost per CRM lead, MQL, SQL; pipeline):\n")
    target = None if s["target_cost_per_sql"] in ("", "unknown") else float(s["target_cost_per_sql"])
    rows = []
    for c, t in sorted(camp.items(), key=lambda kv: -kv[1]["cost"]):
        o = out[c]
        rows.append([c, money(t["cost"], cur), f"{o['lead']:.0f}", f"{o['mql']:.0f}", f"{o['sql']:.0f}",
                     pct(div(o["sql"], o["lead"], 100)), money(div(t["cost"], t["leads"]), cur),
                     money(div(t["cost"], o["lead"]), cur), money(div(t["cost"], o["mql"]), cur),
                     money(div(t["cost"], o["sql"]), cur), f"{o['deals']:.0f}", money(o["pipe"], cur)])
    table(["Campaign", "Spend", "CRM leads", "CRM MQLs", "CRM SQLs", "Lead to SQL", "Cost per lead (LinkedIn)",
           "Cost per CRM lead", "Cost per MQL", "Cost per SQL", "Deals created", "Pipeline"], rows)
    print(f"Target cost per SQL: {s['target_cost_per_sql']} ({'unknown - shown, not scored' if target is None else 'scored'}). "
          f"Target cost per lead: {s['target_cpl']}.\n")
    print(f"CRM contacts with source {s['crm_linkedin']} in the window whose utm_campaign matches no campaign: {no_join}.\n")
    print(f"CRM leads by company size (icp_employees = {s.get('icp_employees')}, from Number of Employees):\n")
    rows = []
    for c in sorted(camp, key=lambda x: -camp[x]["cost"]):
        o = out[c]
        n = o["lead"]
        rows.append([c, f"{n:.0f}", f"{o['icp']:.0f} ({pct(div(o['icp'], n, 100))})",
                     f"{o['small']:.0f} ({pct(div(o['small'], n, 100))})", f"{o['large']:.0f} ({pct(div(o['large'], n, 100))})",
                     f"{o['emp_unknown']:.0f}"])
    table(["Campaign", "CRM leads", "In ICP size", "Under ICP size", "Over ICP size", "Size unknown"], rows)
    print("CRM First Conversion label per campaign (which form the leads came through; lead_forms maps LinkedIn forms "
          f"to labels: {s['lead_forms'] or 'unknown'}):\n")
    rows = [[c, lab or "(blank)", n] for c in sorted(forms) for lab, n in sorted(forms[c].items(), key=lambda kv: -kv[1])]
    table(["Campaign", "First Conversion", "CRM leads"], rows)
    print("SQLs come from leads weeks earlier (sales cycle): read cost per SQL over the whole window, not by week.\n")


def audience(client_dir, aset, meta, s, cur):
    print("## 4. Audience size and penetration (sizes from linkedin.md audience_sizes; reach from the ad set "
          "reach exports)\n")
    reach = {}
    for tag in ("30d", "60d"):
        p = newest(client_dir, f"linkedin-adset-reach-{tag}*.csv")
        if not p:
            print(f"No {tag} reach export - penetration for {tag} unknown.\n")
            continue
        head, rows = read_export(p, {"Account Name"})
        win = " ".join(x.strip() for x in head if x.startswith("Report "))
        print(f"{tag} reach export: {win}")
        for r in rows:
            reach[(r["Ad Set Name"], tag)] = (num(r["Reach"]), num(r["Average Frequency"]), num(r["Spent"]),
                                              num(r["Impressions"]))
    print()
    rows = []
    for a in sorted(aset, key=lambda x: -aset[x]["cost"]):
        size = s["sizes"].get(a)
        st = "unknown" if size is None else ("fail" if size < AUD_FAIL else "warn" if size < AUD_WARN else "pass")
        r30, r60 = reach.get((a, "30d")), reach.get((a, "60d"))
        p30 = div(r30[0], size, 100) if r30 and size else None
        p60 = div(r60[0], size, 100) if r60 and size else None
        f30w = r30[1] / (30 / 7) if r30 else None
        f60w = r60[1] / (60 / 7) if r60 else None
        pst = "unknown"
        if p30 is not None and p60 is not None:
            pst = "raise budget (under Falco's bar)" if p30 < PEN_30 or p60 < PEN_60 else (
                "healthy" if p30 >= PEN_HEALTHY else "between bars")
        rows.append([a, f"{size:,}" if size else "unknown", st,
                     f"{r30[0]:,.0f}" if r30 else "-", pct(p30), f"{r60[0]:,.0f}" if r60 else "-", pct(p60), pst,
                     f"{r30[1]:.2f}" if r30 else "-", f"{r60[1]:.2f}" if r60 else "-",
                     f"{f30w:.2f}" if f30w is not None else "-", f"{f60w:.2f}" if f60w is not None else "-"])
    table(["Ad set", "Audience size", f"Size status (<{AUD_FAIL//1000}k fail, <{AUD_WARN//1000}k warn)", "Reach 30d",
           "Penetration 30d", "Reach 60d", "Penetration 60d", "Penetration read (30d<25% or 60d<40% raise; 35%+ healthy)",
           "Avg frequency 30d", "Avg frequency 60d", "Frequency a week, 30d", "Frequency a week, 60d"], rows)
    print("Penetration over 100% means the audience size is out of date or Audience Expansion is adding people. "
          f"Frequency a week = average frequency / weeks in the window (Falco: over {FREQ_WEEK_MAX:.0f} a week = rotate). "
          "30-day and 60-day frequencies cannot show a weekly climb on their own; fatigue is judged on click-through "
          "(section 6), frequency only supports it.\n")


def who(client_dir, camp, s):
    print("## 5. Who you paid for (professional demographics, by campaign; LinkedIn's numbers are approximate "
          "and small values hidden, so shares are of the impressions shown)\n")
    facets = [("company-size", "Company size"), ("seniority", "Job seniority"), ("job-function", "Job function"),
              ("job-title", "Job title"), ("industry", "Company industry"), ("location", "Country/Region"),
              ("company", "Company")]
    data = {}
    for f, col in facets:
        p = newest(client_dir, f"linkedin-demographics-{f}_*.csv")
        if not p:
            print(f"No {f} demographics export - unknown.\n")
            continue
        _, rows = read_export(p, {col})
        data[f] = (col, rows)
    lo, hi = 50, 500
    m = re.match(r"\s*(\d+)\s*-\s*(\d+)", s.get("icp_employees", ""))
    if m:
        lo, hi = int(m.group(1)), int(m.group(2))
    summary = []
    for c in sorted(camp, key=lambda x: -camp[x]["cost"]):
        line = [c]
        if "company-size" in data:
            col, rows = data["company-size"]
            rr = [r for r in rows if r["Campaign Name"] == c]
            tot = sum(num(r["Impressions"]) for r in rr)
            small = sum(num(r["Impressions"]) for r in rr if r[col] in SMALL_SIZES)
            large = sum(num(r["Impressions"]) for r in rr if r[col] in LARGE_SIZES)
            small_leads = sum(num(r["Leads"]) for r in rr if r[col] in SMALL_SIZES)
            leads = sum(num(r["Leads"]) for r in rr)
            line += [pct(div(small, tot, 100)), pct(div(large, tot, 100)), pct(div(tot - small - large, tot, 100)),
                     pct(div(small_leads, leads, 100))]
        else:
            line += ["-"] * 4
        if "seniority" in data:
            col, rows = data["seniority"]
            rr = [r for r in rows if r["Campaign Name"] == c]
            tot = sum(num(r["Impressions"]) for r in rr)
            low = sum(num(r["Impressions"]) for r in rr if r[col].lower() in LOW_SENIORITY)
            line += [pct(div(low, tot, 100))]
        else:
            line += ["-"]
        summary.append(line)
    print(f"Summary (company size under {lo} = 1, 2-10, 11-50; over {hi} = 501+; low seniority = Entry, Training, Unpaid):\n")
    table(["Campaign", f"Impressions under {lo} employees", f"Over {hi}", f"In {lo}-{hi}", f"Leads under {lo} (LinkedIn)",
           "Impressions at low seniority"], summary)
    for f, col in facets:
        if f not in data:
            continue
        col, rows = data[f]
        for c in sorted(camp, key=lambda x: -camp[x]["cost"]):
            rr = sorted([r for r in rows if r["Campaign Name"] == c], key=lambda r: -num(r["Impressions"]))
            if not rr:
                continue
            tot = sum(num(r["Impressions"]) for r in rr)
            limit = 15 if f in ("job-title", "company", "industry") else 40
            print(f"{col} - {c} ({len(rr)} rows shown by LinkedIn{', top ' + str(limit) if len(rr) > limit else ''}):\n")
            out = []
            for r in rr[:limit]:
                imp = num(r["Impressions"])
                flag = ""
                if f == "location" and s["target_market"].lower() == "europe" and r[col].lower() not in EUROPE:
                    flag = "outside target_market"
                out.append([r[col], f"{imp:,.0f}", pct(div(imp, tot, 100)), f"{num(r['Clicks']):,.0f}",
                            pct(num(r["Average CTR"]) * 100, 2), f"{num(r['Leads']):,.0f}", flag])
            table([col, "Impressions", "Share", "Clicks", "CTR", "Leads", "Note"], out)


def creative(rows, aset, ad, meta, weeks, pull):
    print("## 6. Ads: count, age and click-through trend (full Mon-Sun weeks)\n")
    first, last_spend = {}, {}
    wk_ad = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))
    wk_set = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0, 0.0]))
    t0 = min(day(r["Start Date (in UTC)"]) for r in rows)
    for r in rows:
        d = day(r["Start Date (in UTC)"])
        n, a = r["Ad Name"], r["Ad Set Name"]
        if num(r["Impressions"]) > 0:
            first[n] = min(first.get(n, d), d)
            last_spend[n] = max(last_spend.get(n, d), d)
        w = week_start(d)
        wk_ad[n][w][0] += num(r["Impressions"])
        wk_ad[n][w][1] += num(r["Clicks"])
        wk_set[a][w][0] += num(r["Impressions"])
        wk_set[a][w][1] += num(r["Clicks"])
        wk_set[a][w][2] += num(r["Spent"])
    recent = pull - dt.timedelta(days=14)
    print(f"Ads per ad set with impressions in the last 14 days (Falco 4.7: at least {MIN_ADS}), and age "
          f"(first impression in the export; an ad live on the export's first day {t0} started earlier - read its "
          f"start date from linkedin.md):\n")
    out = []
    for a in sorted(aset, key=lambda x: -aset[x]["cost"]):
        ads = [n for n in ad if meta[n][1] == a]
        live = [n for n in ads if last_spend.get(n) and last_spend[n] >= recent]
        for n in sorted(ads):
            age = (pull - first[n]).days if n in first else None
            since = f"{first[n]}" + (" (or earlier)" if first.get(n) == t0 else "")
            out.append([a, n, since, f"{age}+" if first.get(n) == t0 else age, "yes" if n in live else "no",
                        f"{len(live)} live" if n == sorted(ads)[0] else ""])
    table(["Ad set", "Ad", "First impression in export", "Days live at pull", "Live last 14 days", "Ad set count"], out)
    print(f"Weekly click-through by ad set (Falco: CTR down {FATIGUE_WEEKS}+ consecutive weeks = fatigue):\n")
    labels = [w.strftime("%b %d") for w in weeks]
    out, verdict = [], []
    for a in sorted(aset, key=lambda x: -aset[x]["cost"]):
        ctr = [div(wk_set[a][w][1], wk_set[a][w][0], 100) for w in weeks]
        out.append([a] + [pct(x, 2) for x in ctr])
        acct = [(sum(wk_set[x][w][0] for x in wk_set), sum(wk_set[x][w][1] for x in wk_set)) for w in weeks]
        own = [(wk_set[a][w][0], wk_set[a][w][1]) for w in weeks]
        fr = fatigue_read(own, [(t_[0] - o[0], t_[1] - o[1]) for t_, o in zip(acct, own)])
        impr = [wk_set[a][w][0] for w in weeks]
        verdict.append([a, fr["weeks"], fr["streak"], pct(fr["f4"], 2), pct(fr["l4"], 2), pct(fr["change"]),
                        ", ".join(pct(x, 2) for x in fr["last2"]), pct(fr["rest_change"]), pct(fr["gap"]),
                        f"{impr[0]:,.0f} -> {impr[-1]:,.0f}", fr["read"]])
    table(["Ad set"] + labels, out)
    print("Read: " + RULE_TEXT + "\n")
    table(["Ad set", "Weeks of data", "Weeks falling in a row (to the last week)", "CTR 4 weeks before",
           "CTR last 2 weeks", "Change", "Last 2 weeks", "Rest of account", "Gap (points)",
           "Weekly impressions first -> last week", "Read"], verdict)
    print("Fatigue read by live ad (same rule):\n")
    fat = []
    for a in sorted(aset, key=lambda x: -aset[x]["cost"]):
        for n in sorted(x for x in ad if meta[x][1] == a and last_spend.get(x) and last_spend[x] >= recent):
            own_ad = [(wk_ad[n][w][0], wk_ad[n][w][1]) for w in weeks]
            acct = [(sum(wk_set[x][w][0] for x in wk_set), sum(wk_set[x][w][1] for x in wk_set)) for w in weeks]
            fa = fatigue_read(own_ad, [(t_[0] - o[0], t_[1] - o[1]) for t_, o in zip(acct, own_ad)], per_ad=True)
            fat.append([a, n, fa["weeks"], f"{fa['clicks4']:.0f}", pct(fa["f4"], 2), pct(fa["l4"], 2),
                        pct(fa["change"]), ", ".join(pct(x, 2) for x in fa["last2"]), pct(fa["rest_change"]),
                        pct(fa["gap"]), fa["read"]])
    table(["Ad set", "Ad", "Weeks of data", "Clicks a week, 4 before", "CTR 4 weeks before", "CTR last 2 weeks",
           "Change", "Last 2 weeks", "Rest of account", "Gap (points)", "Read"], fat)
    print("Weekly click-through by ad (ads with impressions in the window):\n")
    out = []
    for a in sorted(aset, key=lambda x: -aset[x]["cost"]):
        for n in sorted(x for x in ad if meta[x][1] == a):
            ctr = [div(wk_ad[n][w][1], wk_ad[n][w][0], 100) for w in weeks]
            out.append([a, n] + [pct(x, 2) for x in ctr])
    table(["Ad set", "Ad"] + labels, out)


def pacing(client_dir, rows, camp, cur):
    print("## 7. Pacing against the budget sheet (LinkedIn rows)\n")
    spend = defaultdict(float)
    days = defaultdict(set)
    for r in rows:
        d = day(r["Start Date (in UTC)"])
        spend[(r["Campaign Name"], d.strftime("%Y-%m"))] += num(r["Spent"])
        days[d.strftime("%Y-%m")].add(d)
    out = []
    for mth in sorted(days):
        p = os.path.join(client_dir, "raw/budget", f"budget_{mth}.csv")
        if not os.path.exists(p):
            continue
        y, m = int(mth[:4]), int(mth[5:])
        dim = ((dt.date(y + m // 12, m % 12 + 1, 1)) - dt.date(y, m, 1)).days
        covered = len(days[mth])
        for b in csv.DictReader(open(p, encoding="utf-8-sig")):
            if b.get("Channel", "").strip().lower() != "linkedin" or b.get("Campaign") == "TOTAL":
                continue
            c = b["Campaign"]
            bud = num(b["Monthly budget"])
            exp = bud * covered / dim
            out.append([mth, c, money(bud, cur), f"{covered} of {dim}", money(exp, cur), money(spend[(c, mth)], cur),
                        pct(div(spend[(c, mth)], exp, 100))])
    if out:
        table(["Month", "Campaign", "Monthly budget", "Days in export", "Expected for those days", "Spend",
               "Spend / expected"], out)
        print("Context, not scored.\n")
    else:
        print("No budget sheet with LinkedIn rows - pacing unknown.\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("client_dir")
    ap.add_argument("--pull-date", help="YYYY-MM-DD (default: the day after the ad export ends)")
    a = ap.parse_args()
    cd = a.client_dir
    s, notes = load_settings(cd)
    cur = s.get("currency", "EUR")
    p = newest(cd, "linkedin-ad-performance-daily*.csv")
    if not p:
        raise SystemExit("STOP: no linkedin-ad-performance-daily*.csv in raw/performance/linkedin")
    head, rows = read_export(p, {"Start Date (in UTC)"})
    ds = sorted({day(r["Start Date (in UTC)"]) for r in rows})
    t0, t1 = ds[0], ds[-1]
    pull = dt.date.fromisoformat(a.pull_date) if a.pull_date else t1 + dt.timedelta(days=1)
    weeks = []
    w = week_start(t0)
    if w < t0:
        w += dt.timedelta(days=7)
    while w + dt.timedelta(days=6) <= t1:
        weeks.append(w)
        w += dt.timedelta(days=7)
    print(f"# audit-linkedin numbers - {os.path.basename(os.path.abspath(cd))}, pull {pull}\n")
    print(f"Ad export: {os.path.basename(p)}; window {t0} to {t1}; {len(rows)} rows; {len(weeks)} full weeks "
          f"({weeks[0]} to {weeks[-1] + dt.timedelta(days=6)}). Report rows above the columns: {len(head)}.")
    print(f"Settings: target_market {s['target_market']}, min_results_week {s['min_results_week']}, "
          f"target_cost_per_sql {s['target_cost_per_sql']}, audience sizes for {len(s['sizes'])} ad sets.")
    for n in notes:
        print("NOTE:", n)
    print()
    camp, aset, ad, meta = overview(rows, cur, t0, t1)
    volume(rows, aset, s, weeks)
    res = crm_section(cd, s, camp, cur, t0, t1)
    if res:
        out, forms, by_month, no_join = res
        crm_by_month(rows, by_month, camp)
        crm_judge(out, forms, no_join, camp, s, cur)
    audience(cd, aset, meta, s, cur)
    who(cd, camp, s)
    creative(rows, aset, ad, meta, weeks, pull)
    pacing(cd, rows, camp, cur)


if __name__ == "__main__":
    main()
