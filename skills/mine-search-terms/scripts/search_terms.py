"""mine-search-terms: every number for the search terms read.

Claude only reads the output and writes themes.json. Stdlib only, called by
path; the exports are read by google_export.py next to it:

  python -I <plugin>/skills/mine-search-terms/scripts/search_terms.py <client_dir>
  python -I .../search_terms.py <client_dir> --themes <themes.json>

Pass 1 (no --themes) prints, per campaign, the clicks Google discloses against
total clicks, cost per lead action, the waste bar and the break-even conversion
rate, then the candidate lists: wrong-intent pattern hits, waste (four
conditions), unmeasured, winners, drift and a word table.
Pass 2 (--themes) reads Claude's themes.json, works out which search terms each
proposed negative would block, checks it blocks no converting term and no
existing keyword, prints the totals by theme and writes the upload file.

Reads, from <client_dir>:
  raw/performance/google/google-search-terms*.csv      (newest; sets the window)
  raw/performance/google/google-campaign-daily*.csv    (total clicks and cost)
  raw/performance/google/google-keyword*.csv           (existing keywords)
  raw/performance/google/google-conversion-actions*.csv (which actions count)
  wiki/google.md "Report settings" (campaign_naming, target_cpa, lead_actions)
  wiki/context.md "Reporting" (currency)

Google's export format: UTF-16, tab-separated, 2 title rows, a "Total: ..." row,
commas in every number, "> 90%" / "< 10%" kept as bounds, " --" read as blank.
"""

import argparse
import csv
import datetime as dt
import importlib.util
import json
import os
import re
import sys
from collections import defaultdict

sys.dont_write_bytecode = True  # no cache files next to the script it imports

# One Google reader in paid-os: google_export.py, next to this script.
_spec = importlib.util.spec_from_file_location("google_export",
                                               os.path.join(os.path.dirname(os.path.abspath(__file__)), "google_export.py"))
gx = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gx)
read_section, read_google, window_dates = gx.read_section, gx.read_google, gx.window_dates

# Rebecca Rae Barton, wasted-spend-finder (MIT): minimum clicks and CPA multiplier.
# Competitor campaigns take the non-brand row (her table has no competitor row).
WASTE_RULES = {"brand": (50, 2.0), "nonbrand": (25, 3.0)}

# Wrong-intent patterns (Rebecca's negative themes, B2B SaaS words). A hit is a
# candidate only: Claude decides in themes.json.
INTENT_PATTERNS = {
    "jobs and careers": r"\b(jobs?|careers?|salary|salaries|hiring|vacanc\w*|internships?|resume|cv|interview)\b",
    "free and cheap": r"\b(free(?! trial)|cheap|cheapest|discount|coupon|crack(ed)?|torrent)\b",
    "students and learning": r"\b(students?|course|courses|certification|degree|exam|definition|meaning|what is|how to|tutorial|pdf|template|example)\b",
    "personal, not business": r"\b(personal|household|family|home|budget app|budgeting app|my own)\b",
    "do it yourself": r"\b(excel|spreadsheet|sheets|diy)\b",
}

STOPWORDS = {"a", "an", "and", "the", "for", "of", "to", "in", "on", "with", "vs", "best", "top", "my", "by", "at", "or"}
FILLER = {"a", "an", "and", "the", "for", "of", "to", "in", "on", "with", "by", "at", "or"}  # word table only

MIN_WINNER_CONV = 2  # Corey: one conversion on a few clicks is noise

# Buying words: a negative that blocks a search holding one of these is a FIX in pass 2.
# Only words a job, student or free-tool modifier cannot outweigh ("software jobs" is still a job search).
BUYING = re.compile(r"\b(trial|demo|pricing|price|prices|quote|buy|purchase)\b")

LEAD_HINT = "lead_actions in wiki/google.md Report settings"


# ---------- load ----------

def num(v):
    """The number alone: None when blank, a bound ('> 90%') read as its number."""
    return gx.val(v)[0]


def newest(client_dir, pattern):
    return gx.newest(client_dir, gx.GOOGLE, pattern)


def load_settings(client_dir):
    s = {"currency": "EUR", "campaign_naming": "unknown", "campaign_themes": "unknown", "target_cpa": "unknown", "lead_actions": "unknown"}
    wiki = os.path.join(client_dir, "wiki")
    s.update(read_section(os.path.join(wiki, "context.md"), "Reporting") or {})
    g = read_section(os.path.join(wiki, "google.md"), "Report settings")
    s.update(g or {})
    return s, (None if g is not None else "no '## Report settings' in wiki/google.md - defaults used")


def words(t):
    return [w for w in re.findall(r"[a-z0-9]+", t.lower())]


def content_words(t):
    return {w for w in words(t) if w not in STOPWORDS}


def campaign_kind(name, s):
    """(kind, theme, note). Same rule as audit-google: the client's answer in campaign_themes, then the
    theme part of the name. Never guessed: unlabelled counts as nonbrand until answered, and the note asks."""
    theme, note = gx.theme_of(name, s["campaign_naming"], s["campaign_themes"])
    return ("brand" if theme == "brand" else "nonbrand"), theme, note


# ---------- per campaign ----------

def campaign_numbers(client_dir, s, terms, t_start, t_end, notes):
    cur = s["currency"]
    daily_path = newest(client_dir, "google-campaign-daily*.csv")
    conv_path = newest(client_dir, "google-conversion-actions*.csv")
    daily = read_google(daily_path)[2] if daily_path else []
    if not daily_path:
        notes.append("INCOMPLETE: no google-campaign-daily*.csv - total clicks and cost per lead missing")

    camps = sorted({r["Campaign"] for r in terms})
    out = {}
    for c in camps:
        kind, theme, warn = campaign_kind(c, s)
        if warn:
            notes.append(warn)
        out[c] = {"kind": kind, "theme": theme}

    # total clicks and cost in the search term window
    days_seen = defaultdict(set)
    for r in daily:
        d = dt.date.fromisoformat(r["Day"])
        c = r["Campaign"]
        if c not in out:
            continue
        o = out[c]
        if t_start <= d <= t_end:
            o["total_clicks"] = o.get("total_clicks", 0) + (num(r["Clicks"]) or 0)
            o["window_cost"] = o.get("window_cost", 0) + (num(r["Cost"]) or 0)
            days_seen[c].add(d)
    need = (t_end - t_start).days + 1
    for c, o in out.items():
        if len(days_seen[c]) < need:
            notes.append(f"INCOMPLETE: campaign file covers {len(days_seen[c])} of {need} days of the search term window for {c}")
        disclosed = sum(num(r["Clicks"]) or 0 for r in terms if r["Campaign"] == c)
        o["disclosed_clicks"] = disclosed
        o["term_cost"] = sum(num(r["Cost"]) or 0 for r in terms if r["Campaign"] == c)
        o["term_conv"] = sum(num(r["Conversions"]) or 0 for r in terms if r["Campaign"] == c)

    # cost per lead action: campaign cost / lead conversions over the conversion export's window
    lead_set = [x.strip().lower() for x in s["lead_actions"].split(",") if x.strip() and s["lead_actions"] != "unknown"]
    conv_window = None
    if not conv_path:
        notes.append("no google-conversion-actions*.csv - cost per lead cannot be split; every waste line says 'threshold from inflated conversions'")
    else:
        _, wtext, conv = read_google(conv_path)
        conv_window = window_dates(wtext)
        a, b = conv_window
        if not lead_set:
            notes.append(f"{LEAD_HINT} is unknown - every included action counted; every waste line says 'threshold from inflated conversions'")
        actions = defaultdict(lambda: defaultdict(float))
        for r in conv:
            if r.get("Include in conversions", "").lower() != "yes" or r["Campaign"] not in out:
                continue
            actions[r["Campaign"]][r["Conversion action"]] += num(r["Conversions"]) or 0
        seen_actions = {x.lower() for c in actions for x in actions[c]}
        for x in lead_set:
            if x not in seen_actions:
                notes.append(f"lead action '{x}' from {LEAD_HINT} not found in the conversion actions export")
        for c, o in out.items():
            acts = actions.get(c, {})
            o["actions"] = dict(acts)
            o["all_included"] = sum(acts.values())
            if lead_set:
                o["lead_conv"] = sum(v for k, v in acts.items() if k.lower() in lead_set)
                o["non_lead"] = sorted(k for k, v in acts.items() if k.lower() not in lead_set and v > 0)
            else:
                o["lead_conv"] = o["all_included"]
                o["non_lead"] = None
            cost = sum(num(r["Cost"]) or 0 for r in daily
                       if r["Campaign"] == c and a <= dt.date.fromisoformat(r["Day"]) <= b)
            o["cpa_cost"] = cost
            o["cpa_days"] = len({r["Day"] for r in daily if r["Campaign"] == c and a <= dt.date.fromisoformat(r["Day"]) <= b})
            o["cpa_need"] = (b - a).days + 1

    tcpa = num(s["target_cpa"]) if s["target_cpa"] not in ("", "unknown") else None
    for c, o in out.items():
        o["inflated"] = not lead_set or not conv_path
        o["cpa_window_short"] = bool(conv_path) and o.get("cpa_days", 0) < o.get("cpa_need", 0)
        lc = o.get("lead_conv")
        o["avg_cpa"] = (o["cpa_cost"] / lc) if (lc and o.get("cpa_cost")) else None
        if conv_path and not lc:
            notes.append(f"{c}: 0 lead conversions in the conversion export - no average cost per lead, no waste bar")
        o["cpa_basis"] = "target" if tcpa else "own average (fallback, no target_cpa)"
        o["cpa_for_breakeven"] = tcpa or o["avg_cpa"]
        mn, mult = WASTE_RULES[o["kind"]]
        o["min_clicks"], o["mult"] = mn, mult
        o["spend_bar"] = (o["avg_cpa"] * mult) if o["avg_cpa"] else None
    return out, conv_window, cur


# ---------- pass 1 ----------

def classify(terms, camps, kw):
    """Label every term row: added / excluded / waste / unmeasured / winner, plus intent and drift hits."""
    kw_text = defaultdict(set)   # (campaign, ad group) -> keyword texts
    kw_words = defaultdict(set)  # (campaign, ad group) -> content words of its keywords
    all_kw = set()
    for r in kw:
        key = (r["Campaign"], r["Ad group"])
        kw_text[key].add(r["Keyword"].lower())
        kw_words[key] |= content_words(r["Keyword"])
        all_kw.add((r["Campaign"], r["Keyword"].lower()))
    merged = {}  # one line per search term and campaign: the export can repeat a term (one row per triggering keyword)
    for r in terms:
        key = (r["Search term"].lower(), r["Campaign"])
        m = merged.setdefault(key, {"term": r["Search term"], "campaign": r["Campaign"], "groups": [], "matches": [],
                                    "status": set(), "clicks": 0.0, "impr": 0.0, "cost": 0.0, "conv": 0.0, "rows": 0})
        if r["Ad group"] not in m["groups"]:
            m["groups"].append(r["Ad group"])
        if r["Match type"] not in m["matches"]:
            m["matches"].append(r["Match type"])
        m["status"].add(r["Added/Excluded"].lower())
        m["clicks"] += num(r["Clicks"]) or 0
        m["impr"] += num(r["Impr."]) or 0
        m["cost"] += num(r["Cost"]) or 0
        m["conv"] += num(r["Conversions"]) or 0
        m["rows"] += 1
    out = []
    for m in merged.values():
        c = camps[m["campaign"]]
        t = m["term"]
        clicks, cost, conv = m["clicks"], m["cost"], m["conv"]
        cpc = (cost / clicks) if clicks else None
        be = (cpc / c["cpa_for_breakeven"]) if (cpc and c["cpa_for_breakeven"]) else None
        row = {"term": t, "campaign": m["campaign"], "ad_group": ", ".join(m["groups"]), "groups": m["groups"],
               "match": ", ".join(m["matches"]), "rows": m["rows"], "clicks": clicks, "impr": m["impr"], "cost": cost,
               "conv": conv, "cpc": cpc, "breakeven": be,
               "be_conv": (clicks * be) if be is not None else None}
        is_kw = "added" in m["status"] or (m["campaign"], t.lower()) in all_kw
        variant = all("close variant" in x.lower() for x in m["matches"])
        row["is_keyword"] = is_kw
        row["intent"] = [name for name, pat in INTENT_PATTERNS.items() if re.search(pat, t.lower())]
        # waste: Rebecca's four conditions
        conds = [conv == 0,
                 clicks >= c["min_clicks"],
                 c["spend_bar"] is not None and cost >= c["spend_bar"],
                 row["be_conv"] is not None and row["be_conv"] >= 1]
        row["conds"] = conds
        if "excluded" in m["status"]:
            row["label"] = "already negative"
        elif conv > 0:
            row["label"] = ("keyword, converting" if is_kw else "close variant of a keyword" if variant
                            else "winner" if conv >= MIN_WINNER_CONV else "converted once")
        elif all(conds):
            row["label"] = "waste"
        else:
            row["label"] = "unmeasured"
        loose = any(("phrase" in x.lower() or "broad" in x.lower()) for x in m["matches"])
        row["drift"] = (not is_kw and loose
                        and not any(content_words(t) & kw_words[(m["campaign"], g)] for g in m["groups"]))
        out.append(row)
    return out, kw_text, all_kw


def money(v, cur):
    return "-" if v is None else f"{cur} {v:,.2f}"


def pctf(v):
    return "-" if v is None else f"{v * 100:.1f}%"


def table(head, rows):
    print("| " + " | ".join(head) + " |")
    print("|" + "---|" * len(head))
    for r in rows:
        print("| " + " | ".join(str(x) for x in r) + " |")
    print()


def print_campaigns(camps, cur, conv_window):
    print("## Campaigns")
    if conv_window:
        print(f"Cost per lead action: campaign cost / lead conversions, {conv_window[0]} to {conv_window[1]} (conversion actions export window).\n")
    rows = []
    for c, o in camps.items():
        tot = o.get("total_clicks")
        share = (o["disclosed_clicks"] / tot) if tot else None
        rows.append([c, o["theme"], f"{o['disclosed_clicks']:,.0f} of {tot:,.0f}" if tot is not None else f"{o['disclosed_clicks']:,.0f} of -",
                     pctf(share), f"{o.get('lead_conv', 0):,.0f} of {o.get('all_included', 0):,.0f}",
                     money(o["avg_cpa"], cur) + (" (inflated)" if o["inflated"] else ""),
                     f"{o['min_clicks']} clicks, {o['mult']:g}x = {money(o['spend_bar'], cur)}",
                     o["cpa_basis"]])
    table(["Campaign", "Theme", "Clicks disclosed", "Share disclosed", "Lead conv. of all counted",
           "Cost per lead action", "Waste bar", "Break-even basis"], rows)
    for c, o in camps.items():
        if o.get("non_lead"):
            acts = ", ".join(f"{k} {v:,.0f}" for k, v in sorted(o["actions"].items()))
            print(f"- {c}: conversions counted = {acts}. Non-lead actions counted: {', '.join(o['non_lead'])}. "
                  "Search term conversions include them; winners below are conversions, not leads.")
        if o["inflated"]:
            print(f"- {c}: threshold from inflated conversions (cost per lead could not be split).")
        if o.get("cpa_window_short"):
            print(f"- {c}: campaign file covers {o['cpa_days']} of {o['cpa_need']} days of the conversion export window - cost per lead understated.")
    print()


def term_rows(rows, cur, camps, extra=None):
    out = []
    for r in rows:
        line = [r["term"], r["campaign"], r["ad_group"], r["match"], f"{r['clicks']:,.0f}", money(r["cost"], cur),
                f"{r['conv']:,.0f}", pctf(r["breakeven"]),
                "-" if r["be_conv"] is None else f"{r['be_conv']:.2f}"]
        if extra:
            line.append(extra(r))
        out.append(line)
    return out


TERM_HEAD = ["Search term", "Campaign", "Ad group", "Match", "Clicks", "Cost", "Conv.", "Break-even CVR", "Conv. at break-even"]


def pass1(rows, camps, cur, top):
    by_cost = lambda xs: sorted(xs, key=lambda r: -r["cost"])

    print("## 1. Wrong intent - pattern hits (candidates, any clicks; Claude decides)")
    hits = by_cost([r for r in rows if r["intent"] and r["label"] not in ("already negative",) and not r["is_keyword"]])
    table(TERM_HEAD + ["Pattern"], term_rows(hits, cur, camps, lambda r: ", ".join(r["intent"])))

    print("## 2. Waste - all four conditions met (0 conv, clicks >= min, cost >= waste bar, break-even >= 1 conversion)")
    waste = by_cost([r for r in rows if r["label"] == "waste"])
    table(TERM_HEAD + ["Note"], term_rows(waste, cur, camps,
          lambda r: "threshold from inflated conversions" if camps[r["campaign"]]["inflated"] else ""))

    print(f"## 3. Unmeasured - 0 conversions, not waste (top {top} by cost; which conditions fail)")
    um = by_cost([r for r in rows if r["label"] == "unmeasured" and r["clicks"] > 0])
    names = ["0 conv", "clicks", "cost", "break-even"]
    table(TERM_HEAD + ["Fails"], term_rows(um[:top], cur, camps,
          lambda r: ", ".join(n for n, ok in zip(names, r["conds"]) if not ok)))
    print(f"Unmeasured with clicks: {len(um)} terms, {money(sum(r['cost'] for r in um), cur)}, {sum(r['clicks'] for r in um):,.0f} clicks.\n")

    print(f"## 4. Winners - terms with {MIN_WINNER_CONV}+ conversions that are not keywords or close variants of one")
    win = sorted([r for r in rows if r["label"] == "winner"], key=lambda r: -r["conv"])
    table(TERM_HEAD + ["Note"], term_rows(win, cur, camps,
          lambda r: "conversions include non-lead actions" if camps[r["campaign"]].get("non_lead") or camps[r["campaign"]]["inflated"] else ""))

    once = sorted([r for r in rows if r["label"] == "converted once"], key=lambda r: -r["cost"])
    cv = [r for r in rows if r["label"] == "close variant of a keyword"]
    print(f"Converted once (noise, watch): {len(once)} terms, {sum(r['clicks'] for r in once):,.0f} clicks, {money(sum(r['cost'] for r in once), cur)}. "
          f"Close variants of a keyword that converted: {len(cv)} terms, {sum(r['conv'] for r in cv):,.0f} conv. (Google already serves them through the keyword.)\n")
    print(f"### Converted once, top {top} by cost")
    table(TERM_HEAD + ["Note"], term_rows(once[:top], cur, camps,
          lambda r: "conversions include non-lead actions" if camps[r["campaign"]].get("non_lead") or camps[r["campaign"]]["inflated"] else ""))

    print("## 5. Drift - phrase or broad terms sharing no word with any keyword in their ad group")
    dr = by_cost([r for r in rows if r["drift"] and r["clicks"] > 0])
    table(TERM_HEAD + ["Label"], term_rows(dr, cur, camps, lambda r: r["label"]))

    print(f"## 6. Word table - words and two-word phrases across terms that are not keywords (top {top} by cost)")
    agg = defaultdict(lambda: [0, 0.0, 0.0, 0.0])
    for r in rows:
        if r["is_keyword"] or r["label"] == "already negative":
            continue
        w = words(r["term"])
        grams = set(w) | {" ".join(w[i:i + 2]) for i in range(len(w) - 1)}
        for g in grams:
            if g in FILLER:
                continue
            a = agg[g]
            a[0] += 1; a[1] += r["clicks"]; a[2] += r["cost"]; a[3] += r["conv"]
    wt = sorted(agg.items(), key=lambda kv: (-kv[1][2], kv[0]))[:top]
    table(["Word or phrase", "Terms", "Clicks", "Cost", "Conv."],
          [[g, a[0], f"{a[1]:,.0f}", money(a[2], cur), f"{a[3]:,.0f}"] for g, a in wt])

    print("## Totals")
    for lab in ("keyword, converting", "close variant of a keyword", "winner", "converted once", "waste", "unmeasured", "already negative"):
        xs = [r for r in rows if r["label"] == lab]
        print(f"- {lab}: {len(xs)} terms, {sum(r['clicks'] for r in xs):,.0f} clicks, {money(sum(r['cost'] for r in xs), cur)}, {sum(r['conv'] for r in xs):,.0f} conv.")
    kw_rows = [r for r in rows if r["is_keyword"] and r["conv"] == 0]
    print(f"- keyword, no conversions: {len(kw_rows)} terms, {money(sum(r['cost'] for r in kw_rows), cur)}")
    print()


# ---------- pass 2 ----------

def blocks(neg, match, term):
    """Would negative text `neg` with `match` block search term `term`? Negatives do not match close variants."""
    n, t = words(neg), words(term)
    if match == "exact":
        return n == t
    if match == "phrase":
        k = len(n)
        return any(t[i:i + k] == n for i in range(len(t) - k + 1))
    return set(n) <= set(t)  # broad: every word, any order


CRITERION = {  # Google Ads Editor "Criterion Type" values
    ("campaign", "exact"): "Campaign Negative Exact", ("campaign", "phrase"): "Campaign Negative Phrase",
    ("campaign", "broad"): "Campaign Negative Broad", ("adgroup", "exact"): "Negative Exact",
    ("adgroup", "phrase"): "Negative Phrase", ("adgroup", "broad"): "Negative Broad",
}
POSITIVE = {"exact": "Exact", "phrase": "Phrase", "broad": "Broad"}


def pass2(rows, camps, kw_text, all_kw, themes_path, out_csv, cur):
    spec = json.load(open(themes_path, encoding="utf-8"))
    problems, upload, accepted = [], [], []
    print(f"## Negatives by theme (from {os.path.basename(themes_path)})")
    print("Blocked = search terms in this window the negative would have stopped; a term blocked by an earlier negative counts once, there. Numbers are this window's, not a forecast.\n")
    summary = defaultdict(lambda: [0, 0.0, 0.0, 0])  # kind -> terms, clicks, cost, negatives
    claimed = {}
    by_camp = defaultdict(float)
    for th in spec.get("themes", []):
        kind = th["kind"]
        if kind not in ("intent", "waste", "drift"):
            problems.append(f"theme '{th['theme']}': kind '{kind}' is not intent, waste or drift")
            continue
        lines, shown = [], []
        for n in th["negatives"]:
            match, level = n["match"].lower(), n.get("level", "campaign").lower()
            camp_list = n.get("campaigns") or ([n["campaign"]] if n.get("campaign") else list(camps))
            for c in camp_list:
                if c not in camps:
                    problems.append(f"'{n['text']}': campaign '{c}' not in the search terms export")
                    continue
                hit = [r for r in rows if r["campaign"] == c and r["label"] != "already negative"
                       and (level == "campaign" or n.get("ad_group") in r["groups"])
                       and blocks(n["text"], match, r["term"])]
                conv_hit = [r for r in hit if r["conv"] > 0]
                if conv_hit and n.get("accept_converting"):
                    accepted.append(f"'{n['text']}' ({match}) on {c} blocks converting terms: " + ", ".join(r["term"] for r in conv_hit)
                                    + f" - accepted: {n['accept_converting']}")
                elif conv_hit:
                    problems.append(f"'{n['text']}' ({match}) on {c} blocks converting terms: " + ", ".join(r["term"] for r in conv_hit)
                                    + " - narrow it, or add accept_converting with the reason")
                buy_hit = [r["term"] for r in hit if BUYING.search(r["term"].lower())]
                if buy_hit:
                    problems.append(f"'{n['text']}' ({match}) on {c} blocks searches with a buying word: " + ", ".join(buy_hit) + " - narrow it")
                kw_hit = [k for (kc, k) in all_kw if kc == c and blocks(n["text"], match, k)]
                if kw_hit:
                    problems.append(f"'{n['text']}' ({match}) on {c} blocks existing keywords: " + ", ".join(sorted(kw_hit)))
                if kind == "waste":
                    soft = [r["term"] for r in hit if r["label"] == "unmeasured" and r["clicks"] > 0]
                    if soft:
                        problems.append(f"'{n['text']}' is labelled waste but also blocks unmeasured terms: " + ", ".join(soft) + " - label it intent or narrow it")
                if not hit and kind != "intent":
                    problems.append(f"'{n['text']}' ({match}) on {c} blocks no search term in this window")
                new = [r for r in hit if (r["term"], r["campaign"]) not in claimed]
                for r in new:
                    claimed[(r["term"], r["campaign"])] = th["theme"]
                cl, co = sum(r["clicks"] for r in new), sum(r["cost"] for r in new)
                note = "threshold from inflated conversions" if kind == "waste" and camps[c]["inflated"] else ""
                lines.append([n["text"], match, level if level == "campaign" else f"ad group {n.get('ad_group')}", c,
                              len(new), f"{cl:,.0f}", money(co, cur), note])
                paid = sorted((r for r in new if r["clicks"] > 0), key=lambda r: -r["cost"])
                if paid:
                    shown.append(f"- {n['text']} on {c}: " + "; ".join(
                        f"{r['term']} ({r['clicks']:,.0f} click{'' if r['clicks'] == 1 else 's'}, {money(r['cost'], cur)})" for r in paid))
                by_camp[c] += co
                s = summary[kind]
                s[0] += len(new); s[1] += cl; s[2] += co; s[3] += 1
                upload.append({"Campaign": c, "Ad group": "" if level == "campaign" else n.get("ad_group", ""),
                               "Keyword": n["text"], "Criterion Type": CRITERION[(level, match)]})
        print(f"### {th['theme']} - {kind}")
        if th.get("why"):
            print(th["why"])
        table(["Negative", "Match", "Level", "Campaign", "Terms blocked", "Clicks", "Cost", "Note"], lines)
        if shown:
            print("Blocked terms with clicks:")
            for line in shown:
                print(line)
            print()

    print("## New keywords (winners)")
    klines = []
    for k in spec.get("keywords", []):
        match = k["match"].lower()
        src = [r for r in rows if r["campaign"] == k["campaign"] and r["term"].lower() == k.get("from", k["text"]).lower()]
        if (k["campaign"], k["text"].lower()) in all_kw:
            problems.append(f"keyword '{k['text']}' already exists in {k['campaign']}")
        if (k["campaign"], k["ad_group"]) not in kw_text:
            problems.append(f"keyword '{k['text']}': ad group '{k['ad_group']}' has no keywords in the keyword export - check the name")
        r = src[0] if src else None
        note = ("conversions include non-lead actions" if camps.get(k["campaign"], {}).get("non_lead") or camps.get(k["campaign"], {}).get("inflated") else "")
        klines.append([k["text"], POSITIVE[match], k["campaign"], k["ad_group"],
                       f"{r['clicks']:,.0f}" if r else "-", money(r["cost"], cur) if r else "-",
                       f"{r['conv']:,.0f}" if r else "-", note])
        upload.append({"Campaign": k["campaign"], "Ad group": k["ad_group"], "Keyword": k["text"], "Criterion Type": POSITIVE[match]})
    table(["Keyword", "Match", "Campaign", "Ad group", "Clicks", "Cost", "Conv.", "Note"], klines)

    print("## Totals by kind (each term counted once)")
    for kind in ("intent", "waste", "drift"):
        s = summary[kind]
        print(f"- {kind}: {s[3]} negatives, {s[0]} terms, {s[1]:,.0f} clicks, {money(s[2], cur)}")
    for c, o in camps.items():
        if by_camp.get(c):
            print(f"- {c}: blocked {money(by_camp[c], cur)} of {money(o['term_cost'], cur)} search term cost "
                  f"({by_camp[c] / o['term_cost'] * 100:.1f}%)")
    print()

    print("## Checks")
    if problems:
        for p in problems:
            print(f"- FIX: {p}")
    else:
        print("- No negative blocks " + ("an unaccepted converting term" if accepted else "a converting term")
              + ", an existing keyword or a search with a buying word. Every waste negative blocks waste only.")
    for a_ in accepted:
        print(f"- ACCEPTED: {a_}")
    print()

    if problems:
        print("No upload file written: fix the lines above in themes.json and run pass 2 again.")
        return problems
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["Campaign", "Ad group", "Keyword", "Criterion Type"])
        w.writeheader()
        w.writerows(upload)
    print(f"Upload file: {out_csv} ({len(upload)} rows)")
    return problems


# ---------- main ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("client_dir")
    ap.add_argument("--themes", help="themes.json written by Claude after pass 1")
    ap.add_argument("--pull-date", help="date of the data pull, YYYY-MM-DD (default: the day after the search terms window ends)")
    ap.add_argument("--top", type=int, default=25, help="rows shown in the unmeasured and word tables")
    a = ap.parse_args()

    s, warn = load_settings(a.client_dir)
    notes = [warn] if warn else []
    st_path = newest(a.client_dir, "google-search-terms*.csv")
    kw_path = newest(a.client_dir, "google-keyword*.csv")
    if not st_path:
        sys.exit("No google-search-terms*.csv in raw/performance/google. Give the export instructions in SKILL.md and stop.")
    _, wtext, terms = read_google(st_path)
    t_start, t_end = window_dates(wtext)
    pull = dt.date.fromisoformat(a.pull_date) if a.pull_date else t_end + dt.timedelta(days=1)
    kw = read_google(kw_path)[2] if kw_path else []
    if not kw_path:
        notes.append("INCOMPLETE: no google-keyword*.csv - winners may include terms that are already keywords")

    camps, conv_window, cur = campaign_numbers(a.client_dir, s, terms, t_start, t_end, notes)
    rows, kw_text, all_kw = classify(terms, camps, kw)

    print(f"# Search terms - {os.path.basename(os.path.normpath(a.client_dir))}")
    print(f"Window: {t_start} to {t_end} ({os.path.basename(st_path)}). Data pull: {pull}. "
          f"{len(terms)} search term rows. Lead actions: {s['lead_actions']}. Target cost per conversion: {s['target_cpa']}.\n")
    if notes:
        print("## Notes")
        for n in notes:
            print(f"- {n}")
        print()
    print_campaigns(camps, cur, conv_window)

    if not a.themes:
        pass1(rows, camps, cur, a.top)
        print(f"Next: write projects/optimise/search-terms-{pull}-themes.json, then run again with --themes.")
    else:
        out_csv = os.path.join(a.client_dir, "projects", "optimise", f"search-terms-{pull}-upload.csv")
        pass2(rows, camps, kw_text, all_kw, a.themes, out_csv, cur)


if __name__ == "__main__":
    main()
