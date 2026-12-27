"""analyse-creative: which concepts and ads work, which is tired, which concept to replace.

Every number in the creative read comes from here. Claude only reads the output. Stdlib only.

The rules are written once. Each channel has one small part (load_<channel>) that reads its export
and hands the rules the same shape: one row per day and ad with date, campaign, ad, concept, format,
spend, impressions, clicks, ev (count per conversion), freq, v3 and thru (None where the export has none).
Channels built: Meta (its export is read by meta_export.py) and LinkedIn (read with audit-linkedin's readers and
fatigue rule: weekly click-through, no frequency).

Usage:
  python -I analyse_creative.py <client_dir> [--channel meta|linkedin] [--today YYYY-MM-DD]
                                [--start YYYY-MM-DD] [--end YYYY-MM-DD] [--campaign <exact campaign name>]
  Default window: the 28 days to the last day of data.
"""
import argparse
import csv
import datetime as dt
import importlib.util
import json
import os
import sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")
sys.dont_write_bytecode = True  # no cache files next to the loader it imports

WINDOW = 28  # default read window, days to the last day of data (recent, not lifetime)
JUDGE = 2  # an ad or concept gets a colour once it spent this many times the target cost per conversion
GREEN_SHARE = 10  # green needs at least this share (%) of the campaign's spend
GREEN_COST, RED_COST = 1.10, 1.50  # cost per conversion / target: green up to the first, red over the second
CONCENTRATION = 50  # flag one concept over this share (%) of the campaign's spend
FATIGUE_DAYS = 14  # Meta fatigue: CTR in these last days against the same number of days before
FATIGUE_DROP, FATIGUE_FREQ = 20, 3  # fatigue: CTR down this much (%) or more with frequency over this
WEEK_DROP = 30  # LinkedIn: a tired ad this much (%) under its best week gets no new version
WEAK = 20  # a funnel step is weak when it is this much (%) under the campaign's own rate


# ---------- channel parts ----------

def load_meta(client_dir):
    """Meta: settings from the client's wiki and the ad-level daily export, read by meta_export.py."""
    meta = import_script("analyse-creative", "meta_export.py")
    s, notes = meta.load_settings(client_dir)
    meta.set_kpis(s, notes)
    if "concept" not in s["ad_naming"].split("_"):
        sys.exit("creative read needs a 'concept' part in ad_naming (wiki/meta.md, Report settings)")
    export = meta.newest(client_dir, "raw/performance/meta", "meta-ad*.csv")
    if not export:
        sys.exit("no meta-ad*.csv in raw/performance/meta - INCOMPLETE")
    rows, missing = meta.load_rows(export, s, notes)
    gone = [c for c in ("spend", "impressions", "link_clicks") if c in missing]
    if gone:
        sys.exit(f"{os.path.basename(export)}: missing {', '.join(gone)} - creative read INCOMPLETE")
    meta.add_naming(rows, s)
    for r in rows:
        r["clicks"] = r["link_clicks"]
    return {"label": "Meta", "rows": rows, "events": list(meta.KPIS), "targets": dict(meta.TARGETS),
            "settings_file": "wiki/meta.md", "currency": s["currency"], "low": float(s["min_conversions"]),
            "file": os.path.basename(export), "missing": missing, "notes": notes}


def load_linkedin(client_dir):
    """LinkedIn: settings from the client's wiki and the ad-level daily export, read with audit-linkedin's readers.
    Each campaign is judged on LinkedIn's Leads (Lead generation) or Conversions (Website conversions). No daily
    frequency per ad and no video plays in the export: fatigue is LinkedIn's own rule on click-through (fatigue_li)."""
    li = import_script("audit-linkedin", "audit_linkedin.py")
    s, notes = li.load_settings(client_dir)
    naming = s.get("ad_naming", "")
    if "concept" not in naming.split("_"):
        sys.exit("creative read needs a 'concept' part in ad_naming (wiki/linkedin.md, Report settings)")
    export = li.newest(client_dir, "linkedin-ad-performance-daily*.csv")
    if not export:
        sys.exit("no linkedin-ad-performance-daily*.csv in raw/performance/linkedin - INCOMPLETE")
    _, ads = li.load_ads(export)
    parts = naming.split("_")
    rows = []
    for a in ads:
        r = {"date": a["date"], "campaign": a["campaign"], "adset": a["adset"], "ad": a["ad"], "spend": a["spend"],
             "impressions": a["impr"], "clicks": a["clicks"], "ev": {"Leads": a["leads"], "Conversions": a["conv"]},
             "freq": None, "v3": None, "thru": None}
        vals = a["ad"].split("_")
        for i, p in enumerate(parts):
            if p != "x":
                r[p] = vals[i] if len(vals) == len(parts) else "unparsed"
        rows.append(r)
    targets = {}
    if s["target_cpl"] not in ("", "unknown"):
        try:
            targets["Leads"] = float(s["target_cpl"])
        except ValueError:
            notes.append(f"target_cpl '{s['target_cpl']}' is not a number - ignored")
    return {"label": "LinkedIn", "rows": rows, "events": ["Leads", "Conversions"], "targets": targets,
            "settings_file": "wiki/linkedin.md", "currency": s["currency"], "low": float(s.get("min_conversions", 10)),
            "file": os.path.basename(export), "missing": [], "week_drop": WEEK_DROP, "notes": notes, "fatigue": fatigue_li(li),
            "fatigue_cols": ("CTR 4 weeks before", "CTR last 2 weeks"), "fatigue_span": "last 2 weeks against the 4 before",
            "fatigue_rule": f"Fatigue is checked on ads that are not on target, with this rule: {li.RULE_TEXT} "
                            "Weeks here are 7-day blocks ending on the read's last day. A tired ad that is red is paused, "
                            "not refreshed (the media buyer decides if it comes back). A tired ad whose click-through last "
                            f"week is {WEEK_DROP}% or more under its best week in the read gets no new version. Otherwise "
                            "refresh it."}


def import_script(skill, name):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", skill, "scripts", name)
    spec = importlib.util.spec_from_file_location(name[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def fatigue_li(li):
    """LinkedIn fatigue: CTR of the last 2 weeks against the 4 before them, audit-linkedin's fatigue_read
    per ad, the rest of the account (every other ad) as the account-wide check. Weeks = 7-day blocks to the end day."""
    def check(rows, all_rows, end):
        ad = rows[0]["ad"] if rows else None
        first = min((r["date"] for r in rows if r["impressions"]), default=end)
        weeks, b = [], end
        while b - dt.timedelta(6) >= first - dt.timedelta(6):
            weeks.insert(0, (b - dt.timedelta(6), b))
            b -= dt.timedelta(7)
        own, rest = [], []
        for a, z in weeks:
            mine = in_range(rows, a, z)
            other = [r for r in in_range(all_rows, a, z) if r["ad"] != ad]
            own.append((sum(r["impressions"] or 0 for r in mine), sum(r["clicks"] or 0 for r in mine)))
            rest.append((sum(r["impressions"] or 0 for r in other), sum(r["clicks"] or 0 for r in other)))
        fr = li.fatigue_read(own, rest, per_ad=True)
        out = {"before": fr["f4"], "now": fr["l4"], "freq": None, "change": fr["change"], "tired": fr["read"] == "fatigue"}
        if not out["tired"]:
            out["note"] = fr["read"]
        return out
    return check


CHANNELS = {"meta": load_meta, "linkedin": load_linkedin}


# ---------- maths ----------

def div(a, b, mult=1):
    return None if a is None or b in (None, 0) else a / b * mult


def total(rows, events):
    t = {k: sum(r[k] or 0 for r in rows) for k in ("spend", "impressions", "clicks")}
    t["ev"] = {k: sum(r["ev"].get(k) or 0 for r in rows) for k in events}
    t["CTR"] = div(t["clicks"], t["impressions"], 100)
    return t


def in_range(rows, a, b):
    return [r for r in rows if a <= r["date"] <= b]


def coverage(rows, a, b):
    have = {r["date"] for r in rows}
    return [a + dt.timedelta(i) for i in range((b - a).days + 1) if a + dt.timedelta(i) not in have]


def pct(new, old):
    if new is None or not old:
        return "-"
    return f"{(new - old) / old * 100:+.0f}%"


def f(v, kind="money0"):
    if v is None:
        return "-"
    if kind == "money2":
        return f"{v:,.2f}"
    if kind == "pct":
        return f"{v:.2f}%"
    if kind == "pct0":
        return f"{v:.0f}%"
    return f"{v:,.0f}"


# ---------- rules ----------

def judge(spend, conv, target, campaign_spend):
    """(colour, verdict, bad) for one ad or concept against the target cost per conversion.
    bad = judged and not on target: those get the funnel diagnosis and the fatigue check."""
    if spend < JUDGE * target:
        return "⚪ grey", f"not judged: under {JUDGE}x target spent", False
    if not conv:
        return "🔴 red", f"no conversions after {JUDGE}x target spent", True
    q = spend / conv / target
    if q > RED_COST:
        return "🔴 red", f"cost over {(RED_COST - 1) * 100:.0f}% above target", True
    if q > GREEN_COST:
        return "🟡 yellow", f"cost {(GREEN_COST - 1) * 100:.0f}-{(RED_COST - 1) * 100:.0f}% above target", True
    if spend / campaign_spend * 100 < GREEN_SHARE:
        return "🟡 yellow", f"cost on target, under {GREEN_SHARE}% of spend", False
    return "🟢 green", f"cost on target, {GREEN_SHARE}%+ of spend", False


def funnel(rows):
    """Hook rate (3-second plays / impressions), hold rate (ThruPlays / 3-second plays) and CTR.
    Hook and hold use only the rows that carry video plays, and stay blank without them."""
    seen = [r for r in rows if r["v3"] is not None]
    held = [r for r in seen if r["thru"] is not None]
    return {"hook": div(sum(r["v3"] for r in seen), sum(r["impressions"] or 0 for r in seen), 100),
            "hold": div(sum(r["thru"] for r in held), sum(r["v3"] for r in held), 100),
            "CTR": total(rows, [])["CTR"]}


def daily_frequency(rows):
    """Average daily frequency, weighted by impressions. Reach does not add up across days, so a daily
    export cannot give the frequency of the whole period, which is higher."""
    seen = [r for r in rows if r["freq"] is not None and r["impressions"]]
    return div(sum(r["freq"] * r["impressions"] for r in seen), sum(r["impressions"] for r in seen))


def fatigue(rows, end):
    """CTR in the last FATIGUE_DAYS against the days before, and the recent daily frequency."""
    now = (end - dt.timedelta(FATIGUE_DAYS - 1), end)
    before = (now[0] - dt.timedelta(FATIGUE_DAYS), now[0] - dt.timedelta(1))
    out = {"before": None, "now": total(in_range(rows, *now), [])["CTR"],
           "freq": daily_frequency(in_range(rows, *now)), "change": None, "tired": False}
    first = min((r["date"] for r in rows if r["impressions"]), default=None)
    if first is None or first > before[0]:
        out["note"] = f"under {2 * FATIGUE_DAYS} days of data"
        return out
    out["before"] = total(in_range(rows, *before), [])["CTR"]
    if out["before"] and out["now"] is not None:
        out["change"] = (out["now"] - out["before"]) / out["before"] * 100
    out["tired"] = (out["change"] is not None and out["freq"] is not None
                    and out["change"] <= -FATIGUE_DROP and out["freq"] > FATIGUE_FREQ)
    return out


def diagnose(mine, camp, freq, is_video):
    """The first weak step in hook-funnel order (hook rate, hold rate, CTR, frequency), then the others."""
    weak = []
    for k, label in (("hook", "hook rate"), ("hold", "hold rate"), ("CTR", "CTR")):
        if mine[k] is not None and camp[k] and mine[k] <= camp[k] * (1 - WEAK / 100):
            weak.append(f"{label} {mine[k]:.2f}% against the campaign's {camp[k]:.2f}% ({pct(mine[k], camp[k])})")
    if freq is not None and freq > FATIGUE_FREQ:
        weak.append(f"frequency {freq:.2f}, over {FATIGUE_FREQ}")
    text = "no weak step up to the click"
    if weak:
        text = f"first weak step: {weak[0]}" + (f"; also {'; '.join(weak[1:])}" if len(weak) > 1 else "")
    if is_video and mine["hook"] is None:
        text += " (hook and hold rate not checked: no 3-second plays in the export)"
    return text


def worn_out(rows, weeks, events, drop):
    """(last week's CTR, best week's CTR, how far under) when last week is `drop`% or more under the best week.
    Full 7-day weeks of the read only. None when the channel has no such line or it does not apply."""
    ctrs = [total(in_range(rows, a, b), events)["CTR"] for a, b in weeks if (b - a).days == 6]
    if not drop or not ctrs or ctrs[-1] is None:
        return None
    best = max(c for c in ctrs if c is not None)
    under = (best - ctrs[-1]) / best * 100 if best else 0
    return (ctrs[-1], best, under) if under >= drop else None


def worn_note(worn):
    last, best, under = worn
    return f": last week's CTR {last:.2f}% is {under:.0f}% under its best week, {best:.2f}%"


# ---------- read ----------

def read_campaign(name, rows, ch, start, end):
    """One campaign: result and flags, concepts, ads, diagnosis, week by week."""
    cur = ch["currency"]
    events = [k for k in ch["events"] if any((r["ev"].get(k) or 0) > 0 for r in rows if r["date"] <= end)]
    print(f"\n## {ch['label']} - {name}\n")
    if len(events) != 1:
        print(f"- Not read: the campaign records {len(events)} conversions ({', '.join(events) or 'none'}). "
              "The creative read judges a campaign on exactly one.")
        return None
    k = events[0]
    window = in_range(rows, start, end)
    target, basis = ch["targets"].get(k), f"target in {ch['settings_file']}"
    if not target:
        recent = total(in_range(rows, end - dt.timedelta(WINDOW - 1), end), events)
        target = div(recent["spend"], recent["ev"][k])
        basis = "no target set: the campaign's average over the last 4 weeks"
    if not target:
        print(f"- Not read: no target for {k} and no {k} in the last 4 weeks.")
        return None
    all_ = total(window, events)
    spend, conv = all_["spend"], all_["ev"][k]

    def count(n):
        return f"{n:g}" + (" (low volume)" if n < ch["low"] else "")

    def line(label, group):
        t = total(group, events)
        colour, verdict, bad = judge(t["spend"], t["ev"][k], target, spend)
        return {"name": label, "rows": group, "spend": t["spend"], "conv": t["ev"][k],
                "cost": div(t["spend"], t["ev"][k]), "share": div(t["spend"], spend, 100), "ctr": t["CTR"],
                "colour": colour, "verdict": verdict, "bad": bad}

    def grouped(key):
        out = defaultdict(list)
        for r in window:
            out[r.get(key, "unparsed")].append(r)
        return sorted((line(n, g) for n, g in out.items() if sum(r["spend"] or 0 for r in g)),
                      key=lambda x: (-x["spend"], x["name"]))

    concepts, ads = grouped("concept"), grouped("ad")
    for ad in ads:
        ad["concept"] = ad["rows"][0].get("concept", "unparsed")
        ad["format"] = ad["rows"][0].get("format", "")
        own = [r for r in rows if r["ad"] == ad["name"]]
        ad["fatigue"] = ch["fatigue"](own, ch["rows"], end) if ch.get("fatigue") else fatigue(own, end)
    by_concept = sorted(ads, key=lambda a: (a["concept"], -a["spend"]))

    print(f"Judged on {k}. Target cost per conversion: {cur} {target:,.0f} ({basis}). Window spend {cur} {spend:,.0f}, "
          f"{count(conv)} conversions, cost per conversion {cur} {f(div(spend, conv))}.")
    miss = coverage(window, start, end)
    if miss:
        print(f"\nINCOMPLETE: {len(miss)} days in the window have no row.")
    odd = [a["name"] for a in ads if a["concept"] == "unparsed"]
    if odd:
        print(f"\nINCOMPLETE: {len(odd)} ad names do not follow ad_naming, grouped as 'unparsed': {', '.join(odd)}")

    print("\n### Result\n")
    green = sorted((c for c in concepts if c["colour"].endswith("green") and c["name"] != "unparsed"),
                   key=lambda c: c["cost"])
    if green:
        w = green[0]
        winner = (f"WINNING CONCEPT: {w['name']} - cost per conversion {cur} {w['cost']:,.0f} against {target:,.0f} "
                  f"({pct(w['cost'], target)}), {count(w['conv'])} conversions, {w['share']:.0f}% of spend. "
                  "Winner = the green concept with the lowest cost per conversion.")
        findings = [{"colour": "green", "what": f"Winner: {w['name']}", "do_next": "Brief more iterations",
                     "why": f"{cur} {w['cost']:,.0f} against {target:,.0f} target, {count(w['conv'])} conversions, "
                            f"{w['share']:.0f}% of spend"}]
    else:
        winner = "WINNING CONCEPT: none - no concept is green in this window."
        findings = [{"colour": "grey", "what": "Winner: none", "do_next": "-", "why": "no concept is green in this window"}]
    hue = lambda x: x["colour"].split()[-1]
    print(f"- {winner}")
    weeks, b = [], end
    while b >= start:
        weeks.insert(0, (max(start, b - dt.timedelta(6)), b))
        b -= dt.timedelta(7)
    flags = []
    for ad in ads:
        t = ad["fatigue"]
        if ad["bad"] and t["tired"]:
            do = "Pause it, no refresh" if hue(ad) == "red" else "Refresh the creative"
            worn = worn_out(ad["rows"], weeks, events, ch.get("week_drop"))
            if worn and hue(ad) != "red":
                do = "No new version"
            span = ch.get("fatigue_span", f"last {FATIGUE_DAYS} days against the {FATIGUE_DAYS} before")
            fq = "" if t["freq"] is None else f", frequency {t['freq']:.2f}"
            flags.append(f"FATIGUE: ad {ad['name']} - CTR {t['before']:.2f}% to {t['now']:.2f}% ({t['change']:+.0f}%, "
                         f"{span}){fq}. {do}{worn_note(worn) if do == 'No new version' else ''}.")
            findings.append({"colour": hue(ad), "what": f"Tired ad: {ad['rows'][0].get('id', ad['name'])}",
                             "do_next": do,
                             "why": f"CTR {t['before']:.2f}% to {t['now']:.2f}% ({t['change']:+.0f}%){fq}"
                                    f"{worn_note(worn) if do == 'No new version' else ''}"})
    for c in concepts:
        if c["share"] and c["share"] > CONCENTRATION:
            flags.append(f"ONE CONCEPT OVER {CONCENTRATION}% OF SPEND: {c['name']} holds {c['share']:.0f}% ({cur} "
                         f"{c['spend']:,.0f} of {spend:,.0f}). Lean to more new concepts in the next batch.")
            findings.append({"colour": hue(c), "what": f"Too concentrated: {c['name']}",
                             "do_next": "More new concepts next batch", "why": f"{c['share']:.0f}% of spend"})
    for c in concepts:
        if not c["conv"] and c["spend"] >= JUDGE * target:
            flags.append(f"CONCEPT WITH NO CONVERSIONS AT {JUDGE}x TARGET: {c['name']} - {cur} {c['spend']:,.0f} spent, "
                         f"0 {k}. Replace the concept, do not iterate.")
            findings.append({"colour": hue(c), "what": f"No conversions: {c['name']}",
                             "do_next": "Replace, do not iterate", "why": f"{cur} {c['spend']:,.0f} spent, 0 {k}"})
    flags = flags or ["No flags: no tired ad, no concept over half the spend, no concept at zero."]
    for x in flags:
        print(f"- {x}")

    def table(first, items, is_ad):
        print(f"| {first} | {'Concept' if is_ad else 'Ads'} | Spend {cur} | Share | Conversions | Cost per conversion | "
              "vs target | CTR | Colour | Verdict |")
        print("|" + "---|" * 10)
        for x in items:
            second = x["concept"] if is_ad else len({r["ad"] for r in x["rows"]})
            print(f"| {x['name']} | {second} | {f(x['spend'])} | {f(x['share'], 'pct0')} | {count(x['conv'])} | "
                  f"{f(x['cost'])} | {pct(x['cost'], target)} | {f(x['ctr'], 'pct')} | {x['colour']} | {x['verdict']} |")

    print("\n### Concepts\n")
    table("Concept", concepts, False)
    print("\n### Ads\n")
    table("Ad", by_concept, True)

    print("\n### Diagnosis and fatigue (ads not on target)\n")
    bad = [a for a in ads if a["bad"]]
    if not bad:
        print("- none")
    else:
        camp = funnel(window)
        cb, cn = ch.get("fatigue_cols", (f"CTR {FATIGUE_DAYS} days before", f"CTR last {FATIGUE_DAYS} days"))
        print(f"| Ad | Hook rate | Hold rate | CTR | {cb} | {cn} | Change | Frequency | Fatigue | Diagnosis |")
        print("|" + "---|" * 10)
        for ad in bad:
            m, t = funnel(ad["rows"]), ad["fatigue"]
            change = "-" if t["change"] is None else f"{t['change']:+.0f}%"
            state = "TIRED" if t["tired"] else t.get("note", "not checked" if t["freq"] is None else "no")
            why = diagnose(m, camp, t["freq"], ad["format"] in ("video", "ugc"))
            print(f"| {ad['name']} | {f(m['hook'], 'pct')} | {f(m['hold'], 'pct')} | {f(m['CTR'], 'pct')} | "
                  f"{f(t['before'], 'pct')} | {f(t['now'], 'pct')} | {change} | {f(t['freq'], 'money2')} | {state} | {why} |")
        print(f"\nCampaign in this window: hook rate {f(camp['hook'], 'pct')}, hold rate {f(camp['hold'], 'pct')}, "
              f"CTR {f(camp['CTR'], 'pct')}.")

    print("\n### Week by week (conversions / CTR / frequency)\n")
    print("| Ad | " + " | ".join(f"{a:%b %d} - {b:%b %d}" for a, b in weeks) + " |")
    print("|" + "---|" * (len(weeks) + 1))
    for ad in by_concept:
        cells = []
        for a, b in weeks:
            week = in_range(ad["rows"], a, b)
            t = total(week, events)
            cells.append("-" if not t["impressions"] else
                         f"{t['ev'][k]:g} / {f(t['CTR'], 'pct')} / {f(daily_frequency(week), 'money2')}")
        print(f"| {ad['name']} | " + " | ".join(cells) + " |")

    # ---------- dashboard rows: the same numbers as the tables above, rounded the same way ----------
    def num(v, nd=0):
        return None if v is None else round(v, nd) if nd else float(f"{v:.0f}")

    def row(level, key, x, **extra):
        out = {"channel": ch["label"], "campaign": name, "level": level, "key": key,
               "ads": len({r["ad"] for r in x["rows"]}), "spend": num(x["spend"]), "share": num(x["share"]),
               "conversions": x["conv"], "low_volume": x["conv"] < ch["low"], "cost": num(x["cost"]),
               "vs_target": None if x["cost"] is None else num((x["cost"] - target) / target * 100),
               "ctr": num(x["ctr"], 2), "colour": x["colour"].split()[-1], "verdict": x["verdict"]}
        out.update(extra)
        return out

    tracker = load_tracker(ch["client_dir"])
    table_rows = []
    for c in concepts:
        table_rows.append(row("concept", c["name"], c, concept=c["name"]))
        its = defaultdict(list)
        for r in c["rows"]:
            its[r.get("iteration", "unparsed")].append(r)
        for it in sorted((line(n, g) for n, g in its.items()), key=lambda x: (-x["spend"], x["name"])):
            table_rows.append(row("iteration", f"{c['name']} / {it['name']}", it, concept=c["name"], iteration=it["name"]))
            for ad in sorted((a for a in ads if {r["ad"] for r in it["rows"]} >= {a["name"]}), key=lambda a: -a["spend"]):
                info = tracker.get(ad["name"], {})
                t = ad["fatigue"]
                table_rows.append(row("ad", ad["name"], ad, concept=c["name"], iteration=it["name"], ad=ad["name"],
                                      id=ad["rows"][0].get("id", ""), format=ad["format"],
                                      hook=ad["rows"][0].get("hook", ""), tired=bool(ad["bad"] and t["tired"]),
                                      asset=info.get("Link to creative file", ""), preview=info.get("Preview link", "")))

    weekly = []  # the same weeks as the week-by-week table: spend share and cost per conversion by concept
    for a_, b_ in weeks:
        week_spend = total(in_range(window, a_, b_), events)["spend"]
        for c in concepts:
            t = total(in_range(c["rows"], a_, b_), events)
            weekly.append({"channel": ch["label"], "campaign": name, "week": f"{a_:%b %d} - {b_:%b %d}",
                           "start": str(a_), "concept": c["name"], "spend": num(t["spend"]),
                           "share": num(div(t["spend"], week_spend, 100), 1), "conversions": t["ev"][k],
                           "low_volume": t["ev"][k] < ch["low"], "cost": num(div(t["spend"], t["ev"][k]))})

    # how far the campaign is from its target, in words; empty when there is no cost or no real target (own average)
    cost, gap = div(spend, conv), ""
    if cost is not None and ch["targets"].get(k):
        g = num((cost - target) / target * 100)
        gap = "on target" if g == 0 else f"{abs(g):.0f}% {'above' if g > 0 else 'below'} target"
    summary = {"channel": ch["label"], "campaign": name, "event": k, "currency": cur, "target": num(target),
               "target_basis": basis, "start": str(start), "end": str(end), "spend": num(spend),
               "conversions": conv, "cost": num(cost), "target_gap": gap, "winner": w["name"] if green else None}
    result = [dict({"channel": ch["label"], "campaign": name, "kind": "winner" if i == 0 else "flag"}, **x)
              for i, x in enumerate(findings)]
    return {"summary": [summary], "result": result, "table": table_rows, "weekly": weekly}


def load_tracker(client_dir):
    """Creative Tracker export, keyed by ad name: where the asset and the preview live. Empty when there is none."""
    path = os.path.join(client_dir, "raw", "creative", "creative-tracker.csv")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return {r["Ad name"]: r for r in csv.DictReader(fh) if r.get("Ad name")}


def write_dashboard(out_dir, reads, ch, low, argv):
    """One JSON file per dashboard dataset, {rows, meta}: the dashboard draws them and does no maths.
    meta carries this script's own text and its input, so a reader can check and rerun every number."""
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        code = fh.read()
    meta = [{"label": "analyse_creative.py", "value": code, "type": "code", "lang": "python"},
            {"label": "Input", "value": ch["file"]},
            {"label": "Run", "value": "analyse_creative.py " + " ".join(argv)},
            {"label": "Rules", "value": "\n".join(rules(low, ch))}]
    for part in ("summary", "result", "table", "weekly"):
        rows_ = [r for read in reads for r in read[part]]
        with open(os.path.join(out_dir, f"creative-{part}.json"), "w", encoding="utf-8") as fh:
            json.dump({"rows": rows_, "meta": meta}, fh, ensure_ascii=False)
    print(f"\nDashboard data written: {out_dir} (creative-summary, -result, -table, -weekly .json)")


def rules(low, ch=None):
    out = [f"⚪ grey: under {JUDGE}x the target cost spent. 🟢 green: cost per conversion at most "
            f"{(GREEN_COST - 1) * 100:.0f}% above target and at least {GREEN_SHARE}% of the campaign's spend. 🟡 yellow: "
            f"on that cost with less spend, or cost {(GREEN_COST - 1) * 100:.0f}-{(RED_COST - 1) * 100:.0f}% above target. "
            f"🔴 red: cost over {(RED_COST - 1) * 100:.0f}% above target, or no conversions.",
            f"Fatigue is checked on ads that are not on target: CTR down {FATIGUE_DROP}%+ (last {FATIGUE_DAYS} days against "
            f"the {FATIGUE_DAYS} before) with frequency over {FATIGUE_FREQ}. A tired ad that is red is paused, not "
            "refreshed (the media buyer decides if it comes back); otherwise refresh it.",
            f"Frequency = average daily frequency over the last {FATIGUE_DAYS} days (in week by week: that week), weighted "
            "by impressions. The true frequency of the period is higher and a daily export cannot give it, so on real data "
            "this flags fewer ads than it should.",
            f"Weak funnel step = {WEAK}%+ under the campaign's own rate in the window. Low volume under "
            f"{low:g} conversions: direction only."]
    if ch and ch.get("fatigue_rule"):   # a channel with its own fatigue rule (LinkedIn): no daily frequency
        out[1] = ch["fatigue_rule"]
        del out[2]
    return out


def print_rules(low, ch=None):
    print("\n## Rules behind the colours and flags\n")
    for x in rules(low, ch):
        print(f"- {x}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("client_dir")
    ap.add_argument("--channel", choices=sorted(CHANNELS), default="meta")
    ap.add_argument("--today", type=dt.date.fromisoformat, help="only days before it are read (default: today)")
    ap.add_argument("--start", type=dt.date.fromisoformat)
    ap.add_argument("--end", type=dt.date.fromisoformat)
    ap.add_argument("--campaign", help="keep one campaign, by its exact name")
    ap.add_argument("--dashboard", metavar="DIR", help="also write the dashboard's data files (JSON) to this folder")
    a = ap.parse_args()

    ch = CHANNELS[a.channel](a.client_dir)
    ch["client_dir"] = a.client_dir
    rows = ch["rows"]
    today = a.today or dt.date.today()
    last = max((r["date"] for r in rows), default=None)
    if not a.today and last and last > today:  # a real export has no future days: made-up data
        today = last + dt.timedelta(1)
        ch["notes"].append(f"the export runs past today, to {last} (made-up data): read as of {today}")
    days = sorted({r["date"] for r in rows if r["date"] < today})
    if not days:
        sys.exit("no ad rows before the reference day")
    end = a.end or days[-1]
    start = a.start or end - dt.timedelta(WINDOW - 1)

    spent = defaultdict(float)
    for r in in_range(rows, start, end):
        spent[r["campaign"]] += r["spend"] or 0
    names = sorted((c for c in spent if spent[c]), key=lambda c: -spent[c])
    if a.campaign:
        if a.campaign not in names:
            sys.exit(f"no campaign named '{a.campaign}' with spend between {start} and {end}")
        names = [a.campaign]

    print(f"# Numbers from analyse_creative.py (run {dt.datetime.now():%Y-%m-%d %H:%M})\n")
    print("## Data coverage")
    gaps = coverage(rows, days[0], days[-1])
    fresh = "" if days[-1] >= today - dt.timedelta(1) else " (latest day is not yesterday)"
    print(f"- {ch['label']} ad file: {ch['file']}, {days[0]} to {days[-1]}{fresh}, {len(rows)} rows"
          f"{', days with no row: ' + str(len(gaps)) if gaps else ''}"
          f"{', missing columns: ' + ', '.join(ch['missing']) + ' - INCOMPLETE' if ch['missing'] else ''}")
    for n in ch["notes"]:
        print(f"- Note: {n}")

    print(f"\n## Creative read, {start} to {end}")
    reads = []
    for name in names:
        reads.append(read_campaign(name, [r for r in rows if r["campaign"] == name], ch, start, end))
    print_rules(ch["low"], ch)
    if a.dashboard:
        write_dashboard(a.dashboard, [r for r in reads if r], ch, ch["low"], sys.argv[1:])


if __name__ == "__main__":
    main()
