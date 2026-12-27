"""audit-google: every number for the Google Search account audit.

Claude reads the output and writes the audit; it never computes a number.
Stdlib only, called by path. Exports are read by mine-search-terms' google_export.py:

  python -I <plugin>/skills/audit-google/scripts/audit_google.py <client_dir>
  python -I .../audit_google.py <client_dir> --pull-date 2026-10-26 --no-search-terms

Built on, by part:
- campaigns split into brand, non-brand and competitor: Corey Haines
  (advise-ads/references/google-search-playbook.md, account structure) and
  Rebecca Rae Barton (G-ST5)
- impression share, lost to budget, lost to rank: Google
  (https://support.google.com/google-ads/answer/2497703 and /7103314); which of
  the two to fix: Corey, same playbook
- Quality Score by its three parts: Google
  (https://support.google.com/google-ads/answer/6167118), limits Rebecca G-KW3 to 6
- match types and bidding: Corey; zero-conversion keywords: Rebecca G-WS8
- location: Rebecca G-ST11; landing pages: Rebecca G-SE11
- cost per SQL: the client's CRM
Learned from: Silvio Perez (AdConversion), https://www.adconversion.com. Nothing
from his audit is reproduced here.

Reads, from <client_dir>:
  raw/performance/google/google-campaign-daily*.csv     (spend, visibility, bid strategy, budget)
  raw/performance/google/google-keyword*.csv            (match type, the three quality ratings)
  raw/performance/google/google-conversion-actions*.csv (which actions count; by day or by month)
  raw/performance/google/google-location*.csv
  raw/performance/google/google-ad*.csv                 (final URLs, ad strength)
  raw/performance/google/google-search-terms*.csv       (through mine-search-terms' script)
  raw/crm/crm-contacts*.csv, crm-deals*.csv
  raw/budget/budget_YYYY-MM.csv                         (Google rows)
  wiki/google.md "Report settings", wiki/context.md "Reporting"

Google's export format: UTF-16, tab-separated, 2 title rows, a "Total: Account"
row, commas in every number, " --" blank, "> 90%" / "< 10%" as bounds. The
reader drops every total row, strips the commas and keeps both bounds.

Bounds: a share shown as "> 90%" or "< 10%" is a range, not a number. Every
visibility figure is printed as a range (low - high). Any confirmed loss to
budget is a fail, however small; "< 10%" alone cannot confirm one (unknown).
Visibility across days and campaigns: eligible impressions = impressions /
impression share; impression share = total impressions / total eligible; lost
to rank and lost to budget are weighted by eligible impressions.
"""

import argparse
import csv
import datetime as dt
import importlib.util
import os
import re
import subprocess
import sys
from collections import defaultdict

sys.dont_write_bytecode = True  # no cache files next to the script it imports

# One Google reader in paid-os: mine-search-terms' google_export.py.
_spec = importlib.util.spec_from_file_location("google_export", os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "mine-search-terms", "scripts", "google_export.py"))
gx = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gx)
read_section, newest, read_google, val, window_dates = gx.read_section, gx.newest, gx.read_google, gx.val, gx.window_dates

# ---------- limits (each named by its source; no benchmark for spend share or impression share) ----------

# Rebecca Rae Barton G-KW3, G-KW4, G-KW5: share of keywords Google rates "Below average", (pass under, fail over).
FACTOR_BARS = {"Ad relevance": (20.0, 35.0), "Exp. CTR": (20.0, 35.0), "Landing page exp.": (15.0, 30.0)}
# Rebecca Rae Barton G-KW6: the keywords with the most spend all at 7+; 5-6 warns, 4 or less fails.
TOP_KEYWORDS = 20
# paid-os: under this many rated keywords, a share is printed with "low count".
LOW_COUNT = 10

# Corey Haines, broad match: only with 30+ conversions a month, smart bidding and a negative list.
BROAD_MIN_CONV_MONTH = 30
SMART = {"maximize conversions", "target cpa", "target roas", "maximize conversion value"}

# Corey Haines, bidding by conversion volume (conversions a month per campaign).
def corey_bidding(conv_month):
    if conv_month is None:
        return "unknown"
    if conv_month < 15:
        return "Manual CPC or Maximize conversions (no target)"
    if conv_month < 30:
        return "Maximize conversions"
    return "Target CPA near the trailing 30-day actual"

# Rebecca Rae Barton G-WS8: keywords over 100 clicks with 0 conversions.
ZERO_CONV_KW_CLICKS = 100

EUROPE = {
    "albania", "andorra", "austria", "belgium", "bosnia and herzegovina", "bulgaria", "croatia", "cyprus",
    "czechia", "czech republic", "denmark", "estonia", "finland", "france", "germany", "greece", "hungary",
    "iceland", "ireland", "italy", "kosovo", "latvia", "liechtenstein", "lithuania", "luxembourg", "malta",
    "moldova", "monaco", "montenegro", "netherlands", "north macedonia", "norway", "poland", "portugal",
    "romania", "san marino", "serbia", "slovakia", "slovenia", "spain", "sweden", "switzerland",
    "united kingdom", "ukraine",
}

GOOGLE = "raw/performance/google"


# ---------- load ----------

def num(v):
    return val(v)[0] or 0.0


def load_settings(client_dir):
    s = {"currency": "EUR", "campaign_naming": "unknown", "campaign_themes": "unknown", "lead_actions": "unknown", "target_cpa": "unknown",
         "target_cost_per_sql": "unknown", "target_market": "unknown", "crm_google": "Paid Search / Google",
         "crm_created": "Create Date", "crm_sql_date": "Became a Sales Qualified Lead Date",
         "crm_mql_date": "Became a Marketing Qualified Lead Date", "crm_campaign": "utm_campaign",
         "crm_source": "Original Traffic Source", "crm_source_detail": "Original Traffic Source Drill-Down 1",
         "crm_deal_amount": "Amount"}
    s.update(read_section(os.path.join(client_dir, "wiki", "context.md"), "Reporting") or {})
    g = os.path.join(client_dir, "wiki", "google.md")
    notes = []
    if not os.path.exists(g):
        notes.append("no wiki/google.md - Report settings unknown, run update-client-context first")
    s.update(read_section(g, "Report settings") or {})
    return s, notes




def money(v, cur):
    return "-" if v is None else f"{cur} {v:,.2f}"


def pct(v, d=1):
    return "-" if v is None else f"{v:.{d}f}%"


def div(a, b, k=1.0):
    return None if not b else a / b * k


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    print("\n".join(out) + "\n")


def budget_loss(low, high):
    """Status of lost to budget: any confirmed loss is a fail. Google's "< 10%" alone cannot confirm one."""
    if round(low, 1) > 0:
        return "fail"
    return "pass" if round(high, 1) == 0 else "unknown, Google shows under 10%"


def factor_status(name, below, n):
    """Rebecca's limits on the share of keywords rated below average."""
    if below is None:
        return "unknown"
    ok, bad = FACTOR_BARS[name]
    st = "pass" if below < ok else ("fail" if below > bad else "warn")
    return st + (f", low count ({n})" if n < LOW_COUNT else "")


def rng(low, high):
    if low is None:
        return "-"
    return pct(low) if abs(high - low) < 0.05 else f"{low:.1f}-{high:.1f}%"


# ---------- sections ----------

def campaigns(rows, s, notes):
    c = {}
    for r in rows:
        name = r["Campaign"]
        if name not in c:
            th, warn = gx.theme_of(name, s["campaign_naming"], s["campaign_themes"])
            if warn:
                notes.append(warn)
            c[name] = {"theme": th, "type": r.get("Campaign type", ""), "bid": r.get("Bid strategy type", ""),
                       "budget": set(), "cost": 0.0, "clicks": 0.0, "impr": 0.0, "conv": 0.0, "allconv": 0.0,
                       "days": set(), "status": set(), "by_month": defaultdict(float)}
        x = c[name]
        x["cost"] += num(r.get("Cost"))
        x["clicks"] += num(r.get("Clicks"))
        x["impr"] += num(r.get("Impr."))
        x["conv"] += num(r.get("Conversions"))
        x["allconv"] += num(r.get("All conv."))
        x["days"].add(r.get("Day"))
        x["status"].add(r.get("Campaign status", ""))
        if r.get("Budget"):
            x["budget"].add(num(r.get("Budget")))
        x["bid"] = r.get("Bid strategy type", x["bid"])
        if r.get("Day"):
            x["by_month"][r["Day"][:7]] += num(r.get("Cost"))
    return c


def print_budget(c, conv_lead, cur, budgets):
    print("## 2. Spend by campaign theme (context: a share is not good or bad by itself, read it with cost per SQL in section 3)\n")
    search = {k: v for k, v in c.items() if v["type"].lower() in ("search", "")}
    total = sum(v["cost"] for v in search.values())
    themes = defaultdict(lambda: {"cost": 0.0, "conv": 0.0, "lead": 0.0, "clicks": 0.0, "impr": 0.0, "camps": []})
    for k, v in search.items():
        t = themes[v["theme"]]
        t["cost"] += v["cost"]; t["conv"] += v["conv"]; t["clicks"] += v["clicks"]; t["impr"] += v["impr"]
        t["lead"] += conv_lead.get(k, 0.0); t["camps"].append(k)
    rows = []
    for th, t in sorted(themes.items(), key=lambda kv: -kv[1]["cost"]):
        share = div(t["cost"], total, 100)
        rows.append([th, money(t["cost"], cur), pct(share), f"{t['conv']:.0f}", money(div(t["cost"], t["conv"]), cur), f"{t['lead']:.0f}",
                     money(div(t["cost"], t["lead"]), cur)])
    table(["Theme", "Spend", "Share of Search", "Conversions (all counted)",
           "Cost per conversion", "Lead conversions", "Cost per lead conversion"], rows)
    print(f"Search spend total: {money(total, cur)}.\n")

    print("### Campaigns\n")
    rows = []
    for k, v in sorted(c.items(), key=lambda kv: -kv[1]["cost"]):
        b = sorted(v["budget"])
        rows.append([k, v["theme"], v["type"], v["bid"], ", ".join(f"{x:.2f}" for x in b) or "-",
                     money(v["cost"], cur), f"{v['clicks']:.0f}", f"{v['conv']:.0f}",
                     f"{conv_lead.get(k, 0):.0f}", len(v["days"])])
    table(["Campaign", "Theme", "Type", "Bid strategy", "Daily budget", "Spend", "Clicks",
           "Conversions (all)", "Lead conversions", "Days"], rows)
    shared = len({tuple(sorted(v['budget'])) for v in c.values()}) < len(c)
    print(f"Independent budgets: each campaign has its own daily budget in the export: "
          f"{'no - two or more campaigns show the same budget, check for a shared budget' if shared else 'yes (the export cannot show a shared budget by name; equal amounts would be the hint)'}.\n")

    if budgets:
        print("### Spend against the budget sheet (Google rows)\n")
        rows = []
        for (month, camp), plan in sorted(budgets.items()):
            spent = c.get(camp, {}).get("by_month", {}).get(month, 0.0) if camp != "TOTAL" else \
                sum(v["by_month"].get(month, 0.0) for v in c.values())
            days = max((len([d for d in v["days"] if d and d.startswith(month)]) for v in c.values()), default=0)
            y, m = map(int, month.split("-"))
            mdays = ((dt.date(y + (m == 12), m % 12 + 1, 1)) - dt.date(y, m, 1)).days
            exp = plan * days / mdays if mdays else None
            rows.append([month, camp, money(plan, cur), money(spent, cur), f"{days}/{mdays}", money(exp, cur),
                         pct(div(spent, exp, 100), 0)])
        table(["Month", "Campaign", "Monthly budget", "Spent", "Days in data", "Expected to date", "Spent vs expected"], rows)
    return themes, total


def month_of(r):
    """'August 2026' from a by-month export (Month) or a by-day export (Day, 2026-08-01)."""
    if r.get("Day"):
        return dt.date.fromisoformat(r["Day"][:10]).strftime("%B %Y")
    return r.get("Month", "")


def conversion_actions(path, lead_actions, cur):
    """Per campaign: lead conversions, all counted; per action: counted or not."""
    print("## 1. Tracking: which conversion actions count\n")
    if not path:
        print("INCOMPLETE: no google-conversion-actions*.csv - which actions count is unknown.\n")
        return {}, None
    _, _, rows = read_google(path)
    leads = {a.strip().lower() for a in lead_actions.split(",")} if lead_actions not in ("", "unknown") else None
    per_action = defaultdict(lambda: {"cat": "", "inc": set(), "conv": 0.0, "all": 0.0, "camps": set()})
    per_month = defaultdict(lambda: defaultdict(float))
    lead_by_camp = defaultdict(float)
    counted_by_camp = defaultdict(float)
    for r in rows:
        a = r["Conversion action"]
        x = per_action[a]
        x["cat"] = r.get("Conversion category", "")
        x["inc"].add(r.get("Include in conversions", ""))
        x["conv"] += num(r.get("Conversions"))
        x["all"] += num(r.get("All conv."))
        x["camps"].add(r["Campaign"])
        per_month[month_of(r)][a] += num(r.get("Conversions"))
        if r.get("Include in conversions", "").lower() == "yes":
            counted_by_camp[r["Campaign"]] += num(r.get("Conversions"))
            if leads is not None and a.strip().lower() in leads:
                lead_by_camp[r["Campaign"]] += num(r.get("Conversions"))
    total = sum(x["conv"] for x in per_action.values())
    trows = []
    for a, x in sorted(per_action.items(), key=lambda kv: -kv[1]["conv"]):
        is_lead = "unknown" if leads is None else ("yes" if a.lower() in leads else "no")
        trows.append([a, x["cat"], "/".join(sorted(x["inc"])), is_lead, f"{x['conv']:.0f}", pct(div(x["conv"], total, 100)),
                      f"{x['all']:.0f}", len(x["camps"])])
    table(["Conversion action", "Category", "Counts (Include in conversions)", "Lead action (google.md)",
           "Conversions", "Share of counted", "All conv.", "Campaigns"], trows)
    if leads is None:
        print("lead_actions unknown in google.md: ask which actions are leads before judging this check.\n")
    else:
        non = [a for a, x in per_action.items() if a.lower() not in leads and "Yes" in x["inc"]]
        nonconv = sum(per_action[a]["conv"] for a in non)
        print(f"Non-lead actions counted as conversions: {', '.join(non) if non else 'none'} - "
              f"{nonconv:.0f} of {total:.0f} counted conversions ({pct(div(nonconv, total, 100))}).\n")
    print("By month (conversions per action):\n")
    acts = sorted(per_action)
    table(["Month"] + acts, [[m] + [f"{per_month[m].get(a, 0):.0f}" for a in acts] for m in per_month])
    return (lead_by_camp if leads is not None else {}), counted_by_camp


def load_crm(client_dir, s, camps, t0, t1):
    cpath = newest(client_dir, "raw/crm", "crm-contacts*.csv")
    dpath = newest(client_dir, "raw/crm", "crm-deals*.csv")
    out = {k: {"lead": 0, "mql": 0, "sql": 0, "deals": 0, "pipe": 0.0} for k in camps}
    extra = {"source_google_no_join": 0}
    if not cpath:
        return None, extra, None
    src_set = {x.strip().lower() for x in s["crm_google"].split(",")}

    def day(v):
        try:
            return dt.date.fromisoformat((v or "").strip()[:10])
        except ValueError:
            return None

    last = None
    for x in csv.DictReader(open(cpath, encoding="utf-8-sig")):
        created = day(x.get(s["crm_created"]))
        if created and (last is None or created > last):
            last = created
        camp = (x.get(s["crm_campaign"]) or "").strip()
        src = f"{(x.get(s['crm_source']) or '').strip()} / {(x.get(s['crm_source_detail']) or '').strip()}".lower()
        if camp not in out:
            if src in src_set and created and t0 <= created <= t1:
                extra["source_google_no_join"] += 1
            continue
        if created and t0 <= created <= t1:
            out[camp]["lead"] += 1
        q = day(x.get(s["crm_mql_date"]))
        if q and t0 <= q <= t1:
            out[camp]["mql"] += 1
        q = day(x.get(s["crm_sql_date"]))
        if q and t0 <= q <= t1:
            out[camp]["sql"] += 1
    if dpath:
        for x in csv.DictReader(open(dpath, encoding="utf-8-sig")):
            camp = (x.get(s["crm_campaign"]) or "").strip()
            d = day(x.get(s["crm_created"]))
            if camp in out and d and t0 <= d <= t1:
                out[camp]["deals"] += 1
                out[camp]["pipe"] += num(x.get(s["crm_deal_amount"]))
    return out, extra, last


def print_crm(c, crm, extra, last, lead_by_camp, s, cur, t0, t1):
    print("## 3. The CRM is the judge (join: utm_campaign = campaign name; leads by create date, "
          "SQLs by date became SQL, pipeline by deal create date)\n")
    if crm is None:
        print("INCOMPLETE: no crm-contacts*.csv - cost per SQL unknown.\n")
        return
    if last and last < t1:
        print(f"INCOMPLETE: CRM file ends {last}, before the window end {t1}.\n")
    target = None if s["target_cost_per_sql"] in ("", "unknown") else float(s["target_cost_per_sql"])
    by_theme = defaultdict(lambda: defaultdict(float))
    rows = []
    for k, v in sorted(c.items(), key=lambda kv: -kv[1]["cost"]):
        m = crm.get(k, {})
        for f in ("lead", "mql", "sql", "deals", "pipe"):
            by_theme[v["theme"]][f] += m.get(f, 0)
        by_theme[v["theme"]]["cost"] += v["cost"]
        by_theme[v["theme"]]["conv"] += v["conv"]
        by_theme[v["theme"]]["leadconv"] += lead_by_camp.get(k, 0)
        rows.append([k, money(v["cost"], cur), f"{v['conv']:.0f}", f"{lead_by_camp.get(k, 0):.0f}", m.get("lead", 0),
                     m.get("sql", 0), pct(div(m.get("sql", 0), m.get("lead", 0), 100)),
                     money(div(v["cost"], m.get("lead", 0)), cur), money(div(v["cost"], m.get("sql", 0)), cur),
                     f"{div(v['conv'], m.get('lead', 0)) or 0:.2f}"])
    table(["Campaign", "Spend", "Google conversions (all counted)", "Google lead conversions", "CRM leads", "CRM SQLs",
           "Lead to SQL", "Cost per CRM lead", "Cost per SQL", "Google conversions per CRM lead"], rows)
    rows = []
    for th, t in sorted(by_theme.items(), key=lambda kv: -kv[1]["cost"]):
        cps = div(t["cost"], t["sql"])
        st = "unknown (no target_cost_per_sql)" if target is None else ("pass" if cps is not None and cps <= target else "fail")
        rows.append([th, money(t["cost"], cur), int(t["lead"]), int(t["mql"]), int(t["sql"]), money(div(t["cost"], t["lead"]), cur),
                     money(cps, cur), pct(div(t["sql"], t["lead"], 100)), int(t["deals"]), money(t["pipe"], cur), st])
    table(["Theme", "Spend", "CRM leads", "CRM MQLs", "CRM SQLs", "Cost per CRM lead", "Cost per SQL", "Lead to SQL",
           "Deals created", "Pipeline", "Status"], rows)
    tot = {f: sum(t[f] for t in by_theme.values()) for f in ("cost", "lead", "sql", "conv", "leadconv")}
    print(f"All Google: {money(tot['cost'], cur)} spend, {tot['conv']:.0f} Google conversions counted "
          f"({tot['leadconv']:.0f} of them lead actions), {tot['lead']:.0f} CRM leads, {tot['sql']:.0f} CRM SQLs. "
          f"Google conversions per CRM lead: {div(tot['conv'], tot['lead']) or 0:.2f}; lead conversions per CRM lead: "
          f"{div(tot['leadconv'], tot['lead']) or 0:.2f}. Target cost per SQL: {s['target_cost_per_sql']}.")
    print(f"CRM contacts with source {s['crm_google']} in the window whose utm_campaign matches no campaign: "
          f"{extra['source_google_no_join']}.\n")
    print("SQLs come from clicks weeks earlier (sales cycle): read cost per SQL over the whole window, not by week.\n")


def utms(ad_rows):
    print("## 4. Tracking: UTMs on final URLs\n")
    if not ad_rows:
        print("INCOMPLETE: no google-ad*.csv.\n")
        return
    bad = []
    for r in ad_rows:
        url = r.get("Final URL", "")
        m = re.search(r"[?&]utm_campaign=([^&]+)", url)
        if not m or m.group(1) != r["Campaign"]:
            bad.append(f"{r['Campaign']} / {r.get('Ad group', '')}: {url or '(no URL)'}")
    print(f"Ads: {len(ad_rows)}. Final URL with utm_campaign = its campaign name: {len(ad_rows) - len(bad)}. Missing or wrong: {len(bad)}.")
    for b in bad[:20]:
        print(f"- {b}")
    print()


def visibility(rows, c, cur):
    print("## 5. Visibility by theme (what stops us getting more: budget or rank; weighted by eligible impressions, bounds kept as ranges)\n")
    print("Eligible impressions per row = impressions / impression share. Impression share = total impressions / "
          "total eligible. Lost to rank and lost to budget weighted by eligible impressions. A row shown as "
          "'> 90%' or '< 10%' is a range; each figure is printed low-high.\n")
    agg = defaultdict(lambda: {"impr": 0.0, "el_lo": 0.0, "el_hi": 0.0, "el_mid": 0.0, "rank_lo": 0.0, "rank_hi": 0.0,
                               "bud_lo": 0.0, "bud_hi": 0.0, "top_lo": 0.0, "top_hi": 0.0, "bound_impr": 0.0,
                               "no_is_impr": 0.0, "rows": 0, "rank_b": 0, "bud_b": 0})
    for r in rows:
        th = c[r["Campaign"]]["theme"]
        impr = num(r.get("Impr."))
        a = agg[th]
        a["rows"] += 1
        if impr <= 0:
            continue
        isv, isb = val(r.get("Search impr. share"))
        if isv is None:
            a["no_is_impr"] += impr
            continue
        a["impr"] += impr
        # impression share range for this row
        lo, hi = (isv, 100.0) if isb == ">" else ((0.0, isv) if isb == "<" else (isv, isv))
        if isb:
            a["bound_impr"] += impr
        # eligible = impr / IS: high IS gives low eligible
        el_lo = impr / (hi / 100)
        el_hi = impr / (lo / 100) if lo > 0 else None
        el_mid = impr / (isv / 100)
        a["el_lo"] += el_lo
        a["el_hi"] = None if (a["el_hi"] is None or el_hi is None) else a["el_hi"] + el_hi
        a["el_mid"] += el_mid
        for key, col, cnt in (("rank", "Search lost IS (rank)", "rank_b"), ("bud", "Search lost IS (budget)", "bud_b"),
                              ("top", "Search top IS", None)):
            v, b = val(r.get(col))
            v = 0.0 if v is None else v
            vlo, vhi = (v, 100.0) if b == ">" else ((0.0, v) if b == "<" else (v, v))
            if b and cnt:
                a[cnt] += 1
            # weighted by eligible impressions (mid estimate of eligible as the weight)
            a[key + "_lo"] += vlo * el_mid
            a[key + "_hi"] += vhi * el_mid
    out = {}
    trows = []
    for th, a in sorted(agg.items()):
        if not a["el_mid"]:
            continue
        is_lo = a["impr"] / a["el_hi"] * 100 if a["el_hi"] else 0.0
        is_hi = min(100.0, a["impr"] / a["el_lo"] * 100)
        rank = (a["rank_lo"] / a["el_mid"], a["rank_hi"] / a["el_mid"])
        bud = (a["bud_lo"] / a["el_mid"], a["bud_hi"] / a["el_mid"])
        top = (a["top_lo"] / a["el_mid"], a["top_hi"] / a["el_mid"])
        if rank[0] > bud[1]:
            constraint = "rank (fix the page, the ad or the bid before adding budget)"
        elif bud[0] > rank[1]:
            constraint = "budget (raise it if cost per SQL is good; if not, lower bids or narrow the keywords)"
        else:
            constraint = "unclear (ranges overlap)"
        st = budget_loss(*bud)
        out[th] = {"is": (is_lo, is_hi), "rank": rank, "budget": bud, "status": st, "constraint": constraint}
        trows.append([th, f"{a['impr']:,.0f}", f"{a['el_mid']:,.0f}", rng(is_lo, is_hi), rng(*rank), rng(*bud), st,
                      rng(*top), constraint, pct(div(a["bound_impr"], a["impr"], 100), 0),
                      f"{a['rank_b']}/{a['rows']}", f"{a['bud_b']}/{a['rows']}"])
    table(["Theme", "Impressions", "Eligible (est.)", "Impression share", "Lost to rank",
           "Lost to budget", "Lost to budget status", "Top share", "Bigger loss", "Impressions on a bounded share",
           "Days lost to rank shown as bound", "Days lost to budget shown as bound"], trows)
    print("Any confirmed loss to budget is a fail, however small. Impression share and lost to rank have no pass level: "
          "the cause of a rank loss is in section 6.\n")
    return out


def quality_score(kw_rows, c, cur):
    """Google's three parts by theme, then the keywords that cost most. No split by match type: Google
    scores a keyword on exact searches of it, so its match type does not change the score."""
    print("## 6. Why ads rank low: Google's rating of the ad, the click and the page, by theme\n")
    rows = list({(r.get("Keyword"), r.get("Match type"), r.get("Campaign"), r.get("Ad group")): r
                 for r in reversed(kw_rows)}.values())[::-1]
    score = lambda r: val(r.get("Quality Score"))[0]
    theme = lambda r: c.get(r["Campaign"], {}).get("theme", r["Campaign"])
    rated = [r for r in rows if score(r) is not None]
    if not rated:
        print("No keyword has a Quality Score in the export.\n")
        return rows
    by_theme = defaultdict(list)
    for r in rated:
        by_theme[theme(r)].append(r)
    spend = lambda group: sum(num(r.get("Cost")) for r in group)
    trows, weakest = [], []
    for th, group in sorted(by_theme.items(), key=lambda kv: -spend(kv[1])):
        cells, shares = [], []
        for part in FACTOR_BARS:
            marks = [r[part] for r in group if r.get(part, "") not in ("", "--")]
            low = marks.count("Below average")
            share = div(low, len(marks), 100)
            cells.append(f"{low} of {len(marks)}, {pct(share)} ({factor_status(part, share, len(marks))})")
            shares.append((share or 0, part))
        worst = max(shares)[0]
        weakest.append(f"{th}: " + (" and ".join(p for x, p in shares if x == worst) + f" ({pct(worst)})" if worst else "none below average"))
        trows.append([th, len(group)] + cells + [money(spend(group), cur)])
    table(["Theme", "Keywords rated"] + [f"{p} below average" for p in FACTOR_BARS] + ["Spend"], trows)
    print("Weakest part by theme: " + "; ".join(weakest) + ".\n")
    print("Google rates each part against other advertisers on the same search. Limits (Rebecca Rae Barton G-KW3 to 5, her "
          "rules of thumb): ad relevance and expected CTR pass under 20%, fail over 35%; landing page experience pass "
          "under 15%, fail over 30%.\n")
    top = sorted((r for r in rated if theme(r) != "brand"), key=lambda r: -num(r.get("Cost")))[:TOP_KEYWORDS]
    if top:
        low, mid = [r for r in top if score(r) <= 4], [r for r in top if 4 < score(r) < 7]
        print(f"The {len(top)} keywords with the most spend, brand left out (Rebecca G-KW6: all at 7+ pass, some at 5-6 warn, "
              f"any at 4 or less fail): {len(top) - len(low) - len(mid)} at 7+, {len(mid)} at 5-6, {len(low)} at 4 or less: "
              f"{'fail' if low else ('warn' if mid else 'pass')}."
              + ("" if not low else " At 4 or less: " + "; ".join(f"{r['Keyword']} ({score(r):.0f}, {r['Campaign']}, "
                                                                  f"{money(num(r.get('Cost')), cur)})" for r in low) + ".") + "\n")
    return rows


def match_types(kw_rows, c, lead_by_camp, months, st_excluded, cur):
    print("## 7. Match types (Corey's broad match conditions)\n")
    sp = defaultdict(lambda: defaultdict(float))
    for r in kw_rows:
        sp[r["Campaign"]][r.get("Match type", "")] += num(r.get("Cost"))
        sp["(all Search)"][r.get("Match type", "")] += num(r.get("Cost"))
    mts = ["Exact match", "Phrase match", "Broad match"]
    rows = []
    for camp, d in sorted(sp.items(), key=lambda kv: kv[0] != "(all Search)"):
        tot = sum(d.values())
        rows.append([camp, money(tot, cur)] + [f"{money(d.get(m, 0), cur)} ({pct(div(d.get(m, 0), tot, 100))})" for m in mts])
    table(["Campaign", "Keyword spend"] + mts, rows)
    allsp = sum(sp["(all Search)"].values())
    rows = []
    for camp, d in sp.items():
        if camp == "(all Search)" or not d.get("Broad match"):
            continue
        tot = sum(d.values())
        share = div(d["Broad match"], allsp, 100)
        share_camp = div(d["Broad match"], tot, 100)
        conv_m = div(lead_by_camp.get(camp, 0), months) if months else None
        smart = c.get(camp, {}).get("bid", "").lower() in SMART
        neg = st_excluded.get(camp, 0)
        cond = (conv_m is not None and conv_m >= BROAD_MIN_CONV_MONTH) and smart and neg > 0
        status = "pass" if cond else "warn"
        rows.append([camp, money(d["Broad match"], cur), pct(share), pct(share_camp),
                     "-" if conv_m is None else f"{conv_m:.1f}", c.get(camp, {}).get("bid", "-"),
                     "yes" if smart else "no", f"{neg} search terms marked Excluded" if neg else "none seen", status])
    if rows:
        table(["Campaign", "Broad spend", "Share of all Search spend", "Share of campaign", "Lead conversions a month",
               "Bid strategy", "Smart bidding", "Negatives seen", "Status"], rows)
        print(f"Rule: fine with {BROAD_MIN_CONV_MONTH}+ conversions a month (lead actions only), smart bidding and a negative "
              "list; without all three, broad is a warning at any share of spend, never a fail. A negative list "
              "cannot be seen in the exports: 'none seen' means no search term in the window is marked Excluded.\n")
    else:
        print("No broad match keywords.\n")
    zero = [r for r in kw_rows if num(r.get("Clicks")) > ZERO_CONV_KW_CLICKS and num(r.get("Conversions")) == 0]
    print(f"Keywords over {ZERO_CONV_KW_CLICKS} clicks with 0 conversions (Rebecca G-WS8): {len(zero)}"
          + ("" if not zero else ": " + "; ".join(f"{r['Keyword']} ({r['Match type']}, {r['Campaign']}, "
                                                  f"{num(r.get('Clicks')):.0f} clicks, {money(num(r.get('Cost')), cur)})" for r in zero)) + ".\n")


def bidding(c, lead_by_camp, months):
    print("## 8. Bid strategy against conversion volume (Corey's table, lead conversions a month)\n")
    rows = []
    for k, v in sorted(c.items(), key=lambda kv: -kv[1]["cost"]):
        conv_m = div(lead_by_camp.get(k, 0), months) if months and lead_by_camp else None
        allm = div(v["conv"], months) if months else None
        rows.append([k, v["theme"], v["bid"], "-" if allm is None else f"{allm:.1f}",
                     "-" if conv_m is None else f"{conv_m:.1f}", corey_bidding(conv_m)])
    table(["Campaign", "Theme", "Bid strategy", "Conversions a month (all counted)", "Lead conversions a month",
           "Corey's table says"], rows)
    print("Brand on Target impression share and competitor on Maximize clicks optimise for something other than "
          "conversions by design; judge whether that is deliberate, do not read it off the table.\n")


def locations(path, c, s, cur):
    print("## 9. Location\n")
    if not path:
        print("INCOMPLETE: no google-location*.csv.\n")
        return
    _, _, rows = read_google(path)
    by = defaultdict(lambda: {"cost": 0.0, "conv": 0.0, "clicks": 0.0, "camps": defaultdict(float)})
    for r in rows:
        x = by[r["Location"]]
        x["cost"] += num(r.get("Cost")); x["conv"] += num(r.get("Conversions")); x["clicks"] += num(r.get("Clicks"))
        x["camps"][c.get(r["Campaign"], {}).get("theme", r["Campaign"])] += num(r.get("Cost"))
    tot = sum(x["cost"] for x in by.values())
    market = s["target_market"].strip().lower()
    inside = (lambda loc: loc.lower() in EUROPE) if market == "europe" else None
    out_cost, out_conv, trows = 0.0, 0.0, []
    for loc, x in sorted(by.items(), key=lambda kv: -kv[1]["cost"])[:15]:
        flag = "-" if inside is None else ("in market" if inside(loc) else "OUTSIDE")
        trows.append([loc, money(x["cost"], cur), pct(div(x["cost"], tot, 100)), f"{x['conv']:.0f}",
                      money(div(x["cost"], x["conv"]), cur), flag,
                      ", ".join(f"{k} {money(v, cur)}" for k, v in sorted(x["camps"].items(), key=lambda kv: -kv[1]))])
    table(["Location", "Spend", "Share", "Conversions (all)", "Cost per conversion", "Target market", "By theme"], trows)
    if inside is not None:
        for loc, x in by.items():
            if not inside(loc):
                out_cost += x["cost"]; out_conv += x["conv"]
        print(f"Target market (google.md target_market): {s['target_market']}. Spend outside it: {money(out_cost, cur)} "
              f"({pct(div(out_cost, tot, 100))}), {out_conv:.0f} conversions.")
    else:
        print(f"target_market in google.md: {s['target_market']} - the in-market split is unknown.")
    zero = [(l, x["cost"]) for l, x in by.items() if x["conv"] == 0 and x["cost"] > 0]
    print(f"Locations with spend and 0 conversions: {len(zero)}"
          + ("" if not zero else ": " + ", ".join(f"{l} {money(v, cur)}" for l, v in sorted(zero, key=lambda z: -z[1]))) + ".\n")


def landing_pages(ad_rows, c, cur):
    print("## 10. Landing pages and ads (by final URL)\n")
    if not ad_rows:
        print("INCOMPLETE: no google-ad*.csv.\n")
        return
    by = defaultdict(lambda: {"cost": 0.0, "conv": 0.0, "clicks": 0.0, "themes": defaultdict(float), "groups": set()})
    strength = defaultdict(lambda: defaultdict(int))
    for r in ad_rows:
        url = r.get("Final URL", "").split("?")[0]
        x = by[url]
        th = c.get(r["Campaign"], {}).get("theme", r["Campaign"])
        x["cost"] += num(r.get("Cost")); x["conv"] += num(r.get("Conversions")); x["clicks"] += num(r.get("Clicks"))
        x["themes"][th] += num(r.get("Cost"))
        x["groups"].add(r.get("Ad group", ""))
        strength[th][r.get("Ad strength", "") or "-"] += 1
    tot = sum(x["cost"] for x in by.values())
    rows = []
    for url, x in sorted(by.items(), key=lambda kv: -kv[1]["cost"]):
        path = re.sub(r"^https?://[^/]+", "", url) or "/"
        rows.append([url, "home page" if path in ("", "/") else path, money(x["cost"], cur), pct(div(x["cost"], tot, 100)),
                     f"{x['conv']:.0f}", money(div(x["cost"], x["conv"]), cur), pct(div(x["conv"], x["clicks"], 100)),
                     ", ".join(f"{k} {money(v, cur)}" for k, v in x["themes"].items()), len(x["groups"])])
    table(["Final URL", "Page", "Spend", "Share", "Conversions (all)", "Cost per conversion", "Conversion rate",
           "By theme", "Ad groups"], rows)
    print("Ad strength by theme: " + "; ".join(f"{th}: " + ", ".join(f"{k} {v}" for k, v in sorted(d.items()))
                                              for th, d in strength.items()) + "\n")


def search_terms(client_dir, pull, script_dir):
    print("## 11. Search terms (mine-search-terms' script, pass 1, by path)\n")
    read = os.path.join(client_dir, "projects", "optimise", f"search-terms-{pull}.md")
    if os.path.exists(read):
        print(f"A search terms read exists for this pull: projects/optimise/search-terms-{pull}.md - use its themes and totals.\n")
    st = os.path.normpath(os.path.join(script_dir, "..", "..", "mine-search-terms", "scripts", "search_terms.py"))
    if not os.path.exists(st):
        print(f"INCOMPLETE: {st} not found.\n")
        return
    p = subprocess.run([sys.executable, "-I", st, client_dir, "--top", "10"], capture_output=True, text=True, encoding="utf-8")
    if p.returncode != 0:
        print(f"INCOMPLETE: search_terms.py failed: {p.stderr.strip()[-400:]}\n")
        return
    out = p.stdout
    if os.path.exists(read):
        out = out.split("\n## 1. Wrong intent")[0] + "\n(Candidate lists left out: the read above holds them.)\n"
    print("\n".join(l for l in out.splitlines() if not l.startswith("Next: write")))


def excluded_by_campaign(client_dir):
    path = newest(client_dir, GOOGLE, "google-search-terms*.csv")
    out = defaultdict(int)
    if path:
        for r in read_google(path)[2]:
            if r.get("Added/Excluded", "").lower() in ("excluded", "added/excluded"):
                out[r["Campaign"]] += 1
    return out


def load_budgets(client_dir, months):
    out = {}
    for m in months:
        p = os.path.join(client_dir, "raw", "budget", f"budget_{m}.csv")
        if not os.path.exists(p):
            continue
        for r in csv.DictReader(open(p, encoding="utf-8-sig")):
            if (r.get("Channel") or "").strip().lower() == "google":
                out[(m, r["Campaign"].strip())] = num(r.get("Monthly budget"))
    return out


# ---------- main ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("client_dir")
    ap.add_argument("--pull-date", help="YYYY-MM-DD (default: the day after the campaign window ends)")
    ap.add_argument("--no-search-terms", action="store_true", help="skip the search terms section")
    a = ap.parse_args()
    d = a.client_dir
    s, notes = load_settings(d)
    cur = s["currency"]

    cpath = newest(d, GOOGLE, "google-campaign-daily*.csv") or newest(d, GOOGLE, "google-campaign*.csv")
    if not cpath:
        sys.exit("No google-campaign-daily*.csv in raw/performance/google. Give the export instructions in SKILL.md and stop.")
    _, cwin, crows = read_google(cpath)
    t0, t1 = window_dates(cwin)
    files = {"campaign": cpath}
    windows = [(t0, t1)]
    for key, pat in (("keyword", "google-keyword*.csv"), ("conversion actions", "google-conversion-actions*.csv"),
                     ("location", "google-location*.csv"), ("ad", "google-ad_*.csv"), ("search terms", "google-search-terms*.csv")):
        p = newest(d, GOOGLE, pat)
        files[key] = p
        if p and key != "search terms":
            windows.append(window_dates(read_google(p)[1]))
        if not p:
            notes.append(f"INCOMPLETE: no {pat} - the checks that need it are unknown")
    o0, o1 = max(w[0] for w in windows), min(w[1] for w in windows)
    pull = dt.date.fromisoformat(a.pull_date) if a.pull_date else t1 + dt.timedelta(days=1)
    months_n = ((o1 - o0).days + 1) / 30.4

    c = campaigns(crows, s, notes)
    print(f"# Google audit numbers - {os.path.basename(os.path.normpath(d))}")
    print(f"Window: {t0} to {t1} (campaign file); all exports overlap {o0} to {o1}; data pull {pull}. "
          f"Currency {cur}. {len(c)} campaigns, {len(crows)} campaign-day rows. Months in window: {months_n:.2f}.")
    print(f"Settings: campaign_naming {s['campaign_naming']}; lead_actions {s['lead_actions']}; target_cpa {s['target_cpa']}; "
          f"target_cost_per_sql {s['target_cost_per_sql']}; target_market {s['target_market']}.\n")
    print("Files: " + "; ".join(f"{k} {os.path.basename(v) if v else 'MISSING'}" for k, v in files.items()) + "\n")
    if (o0, o1) != (t0, t1):
        notes.append(f"exports cover different windows: audit the overlap {o0} to {o1}")
    if notes:
        print("## Notes")
        for n in dict.fromkeys(notes):
            print(f"- {n}")
        print()

    lead_by_camp, counted_by_camp = conversion_actions(files["conversion actions"], s["lead_actions"], cur)
    months = sorted({r["Day"][:7] for r in crows if r.get("Day")})
    print_budget(c, lead_by_camp, cur, load_budgets(d, months))
    crm, extra, last = load_crm(d, s, c, o0, o1)
    print_crm(c, crm, extra, last, lead_by_camp, s, cur, o0, o1)
    ad_rows = read_google(files["ad"])[2] if files["ad"] else []
    utms(ad_rows)
    visibility(crows, c, cur)
    kw_rows = read_google(files["keyword"])[2] if files["keyword"] else []
    if kw_rows:
        kw_rows = quality_score(kw_rows, c, cur)
        match_types(kw_rows, c, lead_by_camp, months_n, excluded_by_campaign(d), cur)
    else:
        print("## 6-7. Quality Score and match types: INCOMPLETE, no keyword export.\n")
    bidding(c, lead_by_camp, months_n)
    locations(files["location"], c, s, cur)
    landing_pages(ad_rows, c, cur)
    if not a.no_search_terms and files["search terms"]:
        search_terms(d, pull, os.path.dirname(os.path.abspath(__file__)))


if __name__ == "__main__":
    main()
