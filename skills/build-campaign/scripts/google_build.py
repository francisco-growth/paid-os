"""google_build: checks a Google Search campaign.json and writes the Google Ads Editor import file.

Claude writes campaign.json (from the approved brief, plan.md and copy.md); this script checks it and
writes the file. Claude never counts characters or checks keywords by eye. Stdlib only, one file:

  python -I google_build.py <campaign folder>            (reads <folder>/campaign.json)
  python -I google_build.py <campaign folder> --check    (checks only, writes nothing)

Checks (FIX blocks the file, WARN does not):
- Responsive search ads (Google Ads Help; Corey Haines' RSA output spec): 15 headlines of at most 30
  characters, 4 descriptions of at most 90, paths of at most 15, 1 to 3 ads per ad group, no headline twice.
- Assets: at least 4 sitelinks (text 25, descriptions 35) and 4 callouts (25).
- Keywords: the same keyword and match type in two ad groups (bids against itself, Corey); 5-15 keywords
  per ad group (Corey; WARN only).
- Negatives that block one of the campaign's own keywords (broad: all its words in the keyword, any order;
  phrase: its words in that order; exact: the same words).
- Final URLs: https, with utm_campaign = the campaign name (the CRM join key).
- Budget: daily budget x days from start to end = the brief's budget.
- Settings: location option Presence, Search Partners and Display off (Corey).
- Pins (optional): each pinned headline is one of the ad's headlines, at position 1, 2 or 3, at most one
  headline per position. Pinning narrows Google's combinations: pin only what every served ad must say.

campaign.json:
{
  "campaign": "...", "theme": "nonbrand", "start": "YYYY-MM-DD", "end": "YYYY-MM-DD",
  "daily_budget": 90, "brief_budget": 3780, "bid_strategy": "Maximize conversions",
  "location_option": "Presence", "locations": ["..."], "search_partners": false, "display_network": false,
  "negatives": [{"text": "jobs", "match": "phrase"}],
  "ad_groups": [{"name": "...", "final_url": "https://...?...utm_campaign=<campaign>",
                 "keywords": [{"text": "...", "match": "exact"}],
                 "negatives": [],
                 "ads": [{"headlines": [15], "descriptions": [4], "path1": "", "path2": "",
                          "pins": {"<headline text>": 2}}]}],
  "sitelinks": [{"text": "", "description1": "", "description2": "", "final_url": ""}],
  "callouts": ["..."]
}

The import file uses the column names of Google Ads Editor's CSV reference (Campaign, Ad Group, Keyword,
Criterion Type, Headline 1-15, Description 1-4, Path 1, Path 2, Final URL, ...). The campaign is written
Paused, so an import never goes live by itself. Not yet tried on a real import: check Editor's preview the
first time. Sitelinks, callouts, location and the location option are set by hand from plan.md.
"""

import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
from urllib.parse import parse_qs, urlparse

sys.stdout.reconfigure(encoding="utf-8")

LIMITS = {"headline": 30, "description": 90, "path": 15, "sitelink": 25, "sitelink_desc": 35, "callout": 25}
N_HEADLINES, N_DESCRIPTIONS = 15, 4
MAX_ADS, MIN_SITELINKS, MIN_CALLOUTS = 3, 4, 4
KW_MIN, KW_MAX = 5, 15
MATCH = {"exact": "Exact", "phrase": "Phrase", "broad": "Broad"}
BIDS = {"maximize conversions", "maximize clicks", "manual cpc", "target cpa", "target impression share",
        "maximize conversion value", "target roas"}


def words(s):
    return re.findall(r"[a-z0-9']+", s.lower())


def blocks(neg, match, kw):
    """Would this negative block this keyword's own search (the keyword typed as written)?"""
    n, k = words(neg), words(kw)
    if not n:
        return False
    if match == "exact":
        return n == k
    if match == "phrase":
        return any(k[i:i + len(n)] == n for i in range(len(k) - len(n) + 1))
    return set(n) <= set(k)


def url_check(url, camp):
    u = urlparse(url or "")
    if u.scheme != "https":
        return "not https"
    got = parse_qs(u.query).get("utm_campaign", [""])[0]
    return "" if got == camp else f"utm_campaign is '{got or 'missing'}', not {camp}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--check", action="store_true", help="check only, write nothing")
    a = ap.parse_args()
    path = os.path.join(a.folder, "campaign.json")
    if not os.path.exists(path):
        sys.exit(f"no {path}: write campaign.json from plan.md and copy.md first")
    c = json.load(open(path, encoding="utf-8"))
    camp = c["campaign"]
    fix, warn = [], []

    print(f"# Google build check - {camp}\n")

    # settings and budget
    if c.get("location_option", "").lower() != "presence":
        fix.append(f"location option is '{c.get('location_option')}', not Presence")
    if c.get("search_partners") is not False:
        fix.append("Search Partners not off")
    if c.get("display_network") is not False:
        fix.append("Display Network not off")
    if (c.get("bid_strategy") or "").lower() not in BIDS:
        fix.append(f"bid strategy '{c.get('bid_strategy')}' is not a Google Search strategy")
    s, e = dt.date.fromisoformat(c["start"]), dt.date.fromisoformat(c["end"])
    days = (e - s).days + 1
    total = c["daily_budget"] * days
    print(f"Settings: {c.get('theme')} campaign, {c['start']} to {c['end']} ({days} days), daily budget "
          f"{c['daily_budget']:g}, {c.get('bid_strategy')}, location option {c.get('location_option')} "
          f"({', '.join(c.get('locations', [])) or 'no locations listed'}), Search Partners "
          f"{'off' if c.get('search_partners') is False else 'ON'}, Display {'off' if c.get('display_network') is False else 'ON'}.")
    print(f"Budget: {c['daily_budget']:g} x {days} days = {total:,.2f}; brief {c['brief_budget']:,.2f}: "
          f"{'PASS' if abs(total - c['brief_budget']) < 1 else 'FIX'}\n")
    if abs(total - c["brief_budget"]) >= 1:
        fix.append(f"daily budget x days = {total:,.2f}, the brief says {c['brief_budget']:,.2f}")

    # ad groups, keywords, ads
    seen = {}
    rows = []
    for g in c["ad_groups"]:
        name = g["name"]
        kws = g.get("keywords", [])
        if not KW_MIN <= len(kws) <= KW_MAX:
            warn.append(f"ad group {name}: {len(kws)} keywords (Corey: 5-15 sharing one intent)")
        for k in kws:
            m = k["match"].lower()
            if m not in MATCH:
                fix.append(f"ad group {name}: match type '{k['match']}' on '{k['text']}'")
                continue
            key = (" ".join(words(k["text"])), m)
            if key in seen and seen[key] != name:
                fix.append(f"'{k['text']}' {m} is in ad groups {seen[key]} and {name}: one home per keyword")
            seen[key] = name
        bad = url_check(g.get("final_url"), camp)
        if bad:
            fix.append(f"ad group {name} final URL: {bad}")
        ads = g.get("ads", [])
        if not 1 <= len(ads) <= MAX_ADS:
            fix.append(f"ad group {name}: {len(ads)} ads (1 to {MAX_ADS})")
        for i, ad in enumerate(ads, 1):
            h, d = ad.get("headlines", []), ad.get("descriptions", [])
            if len(h) != N_HEADLINES:
                fix.append(f"{name} ad {i}: {len(h)} headlines, not {N_HEADLINES}")
            if len(d) != N_DESCRIPTIONS:
                fix.append(f"{name} ad {i}: {len(d)} descriptions, not {N_DESCRIPTIONS}")
            for j, x in enumerate(h, 1):
                if len(x) > LIMITS["headline"]:
                    fix.append(f"{name} ad {i} headline {j}: {len(x)} characters, over 30: \"{x}\"")
            for j, x in enumerate(d, 1):
                if len(x) > LIMITS["description"]:
                    fix.append(f"{name} ad {i} description {j}: {len(x)} characters, over 90: \"{x}\"")
            pins = ad.get("pins", {})
            for ph, pos in pins.items():
                if ph not in h:
                    fix.append(f"{name} ad {i}: pinned headline \"{ph}\" is not one of its headlines")
                if pos not in (1, 2, 3):
                    fix.append(f"{name} ad {i}: pin position {pos} for \"{ph}\" (1, 2 or 3)")
            if len(set(pins.values())) < len(pins):
                fix.append(f"{name} ad {i}: two headlines pinned to the same position")
            dup = sorted({x for x in h if [y.lower() for y in h].count(x.lower()) > 1})
            if dup:
                fix.append(f"{name} ad {i}: headline used twice: {', '.join(dup)}")
            for p in ("path1", "path2"):
                if len(ad.get(p, "")) > LIMITS["path"]:
                    fix.append(f"{name} ad {i} {p}: {len(ad[p])} characters, over 15")
        rows.append([name, len(kws), ", ".join(sorted({k['match'].lower() for k in kws})), len(ads),
                     max((len(x) for ad in ads for x in ad.get("headlines", [])), default=0),
                     max((len(x) for ad in ads for x in ad.get("descriptions", [])), default=0), g.get("final_url", "")])
    print("| Ad group | Keywords | Match types | Ads | Longest headline | Longest description | Final URL |")
    print("|---|---|---|---|---|---|---|")
    for r in rows:
        print("| " + " | ".join(str(x) for x in r) + " |")
    print()

    # negatives against own keywords
    camp_negs = c.get("negatives", [])
    hits = []
    for g in c["ad_groups"]:
        for k in g.get("keywords", []):
            for n in camp_negs:
                if blocks(n["text"], n["match"].lower(), k["text"]):
                    hits.append(f"campaign negative '{n['text']}' ({n['match']}) blocks keyword '{k['text']}' in {g['name']}")
            for n in g.get("negatives", []):
                if blocks(n["text"], n["match"].lower(), k["text"]):
                    hits.append(f"ad group negative '{n['text']}' ({n['match']}) blocks keyword '{k['text']}' in {g['name']}")
    fix += hits
    print(f"Negatives: {len(camp_negs)} at campaign level, {sum(len(g.get('negatives', [])) for g in c['ad_groups'])} "
          f"at ad group level; blocking an own keyword: {len(hits)}\n")

    # assets
    sl, co = c.get("sitelinks", []), c.get("callouts", [])
    if len(sl) < MIN_SITELINKS:
        fix.append(f"{len(sl)} sitelinks, at least {MIN_SITELINKS}")
    for x in sl:
        if len(x.get("text", "")) > LIMITS["sitelink"]:
            fix.append(f"sitelink '{x['text']}': {len(x['text'])} characters, over 25")
        for dk in ("description1", "description2"):
            if len(x.get(dk, "")) > LIMITS["sitelink_desc"]:
                fix.append(f"sitelink '{x['text']}' {dk}: {len(x[dk])} characters, over 35")
        bad = url_check(x.get("final_url"), camp)
        if bad:
            fix.append(f"sitelink '{x.get('text')}' URL: {bad}")
    if len(co) < MIN_CALLOUTS:
        fix.append(f"{len(co)} callouts, at least {MIN_CALLOUTS}")
    for x in co:
        if len(x) > LIMITS["callout"]:
            fix.append(f"callout '{x}': {len(x)} characters, over 25")
    print(f"Assets: {len(sl)} sitelinks, {len(co)} callouts (set by hand from plan.md; not in the import file).\n")

    print("## Checks")
    for x in fix:
        print(f"- FIX: {x}")
    for x in warn:
        print(f"- WARN: {x}")
    if not fix and not warn:
        print("- all PASS")
    print()

    if fix:
        print(f"Result: FIX ({len(fix)}). No import file until every FIX is gone: fix campaign.json and run again.")
        sys.exit(1)
    if a.check:
        print("Result: PASS (check only, nothing written).")
        return

    head = ["Campaign", "Campaign Type", "Campaign Status", "Budget", "Budget type", "Bid Strategy Type", "Networks",
            "Start Date", "End Date", "Ad Group", "Ad Group Status", "Keyword", "Criterion Type", "Final URL"] + \
           [c_ for i in range(1, 16) for c_ in (f"Headline {i}", f"Headline {i} position")] +            [f"Description {i}" for i in range(1, 5)] + ["Path 1", "Path 2"]
    out = []

    def row(**kw):
        out.append([kw.get(h, "") for h in head])
    row(**{"Campaign": camp, "Campaign Type": "Search", "Campaign Status": "Paused", "Budget": f"{c['daily_budget']:.2f}",
           "Budget type": "Daily", "Bid Strategy Type": c["bid_strategy"], "Networks": "Google search",
           "Start Date": c["start"], "End Date": c["end"]})
    for n in camp_negs:
        row(**{"Campaign": camp, "Keyword": n["text"], "Criterion Type": f"Campaign Negative {MATCH[n['match'].lower()]}"})
    for g in c["ad_groups"]:
        row(**{"Campaign": camp, "Ad Group": g["name"], "Ad Group Status": "Enabled"})
        for k in g["keywords"]:
            row(**{"Campaign": camp, "Ad Group": g["name"], "Keyword": k["text"], "Criterion Type": MATCH[k["match"].lower()],
                   "Final URL": g["final_url"]})
        for n in g.get("negatives", []):
            row(**{"Campaign": camp, "Ad Group": g["name"], "Keyword": n["text"],
                   "Criterion Type": f"Negative {MATCH[n['match'].lower()]}"})
        for ad in g["ads"]:
            r = {"Campaign": camp, "Ad Group": g["name"], "Final URL": g["final_url"], "Path 1": ad.get("path1", ""),
                 "Path 2": ad.get("path2", "")}
            r.update({f"Headline {i}": x for i, x in enumerate(ad["headlines"], 1)})
            r.update({f"Headline {i} position": str(ad.get("pins", {})[x])
                      for i, x in enumerate(ad["headlines"], 1) if x in ad.get("pins", {})})
            r.update({f"Description {i}": x for i, x in enumerate(ad["descriptions"], 1)})
            row(**r)
    f = os.path.join(a.folder, "google-editor-import.csv")
    with open(f, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(head)
        w.writerows(out)
    n_kw = sum(len(g["keywords"]) for g in c["ad_groups"])
    n_ads = sum(len(g["ads"]) for g in c["ad_groups"])
    n_pins = sum(len(ad.get("pins", {})) for g in c["ad_groups"] for ad in g["ads"])
    print(f"Result: PASS. Wrote {os.path.basename(f)}: 1 campaign (Paused), {len(c['ad_groups'])} ad groups, {n_kw} keywords, "
          f"{len(camp_negs) + sum(len(g.get('negatives', [])) for g in c['ad_groups'])} negatives, {n_ads} ads, {n_pins} pinned headlines "
          f"({len(out)} rows). Import in Google Ads Editor (Account > Import > From file), check the preview, "
          "then set location, Presence, sitelinks and callouts by hand from plan.md. Unproven until the first real import.")


if __name__ == "__main__":
    main()
