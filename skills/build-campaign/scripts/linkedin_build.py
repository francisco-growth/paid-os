"""linkedin_build: checks a LinkedIn campaign.json and writes the Campaign Manager setup checklist.

Claude writes campaign.json (from the approved brief, plan.md and copy.md); this script checks it and
writes setup-checklist.md. LinkedIn has no bulk import for campaigns, so the checklist is what a person
follows in Campaign Manager, click by click. Claude never counts characters or checks settings by eye.
Stdlib only, one file:

  python -I linkedin_build.py <campaign folder>            (reads <folder>/campaign.json)
  python -I linkedin_build.py <campaign folder> --check    (checks only, writes nothing)

Checks (FIX blocks the checklist, WARN does not):
- Ads (Nick Christensen's platform-character-limits, single image and document): intro text at most 600
  characters (WARN over 150: LinkedIn cuts it there), headline at most 70, description at most 100.
  Ad names unique.
- Ads per ad set: 4 (Falco 4.7), even rotation (Falco launch checklist part 7).
- URLs: https, utm_source=linkedin, utm_medium=paid_social, utm_campaign = the campaign name (the CRM
  join key), utm_content = the ad name (audit-linkedin T2). Website conversions: every ad lands on the
  brief's destination.
- Audience (15,000 from Falco, 50,000 from LinkedIn's help page): under 15,000 FIX, under 50,000 WARN, unknown WARN.
  Audience Expansion, Audience Network, age, gender or language targeting on: FIX (Falco 3.1-3.3).
  Function and job titles in one ad set: FIX (our judgement: a person must match both). Seniority targeting
  without Entry, Training and Unpaid excluded: FIX (Falco 3.12). A cold ad set that excludes none of
  customers, employees, competitors: FIX; some of them: WARN (Falco 3.8, 3.9).
- Budget: the ad sets' daily budgets x days from start to end = the brief's budget (within 1).
- Signal: weekly budget / expected cost per result under min_results_week (Falco 2.4: 10): WARN.

campaign.json:
{
  "campaign": "linkedin_...", "objective": "website" | "leadgen", "start": "YYYY-MM-DD", "end": "YYYY-MM-DD",
  "brief_budget": 5880, "min_results_week": 10, "destination": "https://.../demo",
  "conversion": "<website conversion or Lead Gen Form name>",
  "retargeting_audiences": ["..."], "launch_day": ["..."],
  "ad_sets": [{"name": "...", "stage": "cold" | "warm", "daily_budget": 105, "expected_cost_per_result": 150,
               "audience_size": 22000, "audience_expansion": false, "audience_network": false,
               "age_gender_language": false, "bidding": "...", "rotation": "even",
               "targeting": {"job_function": [], "seniority": [], "company_size": [], "job_titles": [],
                             "locations": [], "industries": []},
               "exclusions": {"lists": ["customers", "employees", "competitors"], "seniority": [],
                              "job_function": [], "job_titles": [], "company_size": [], "audiences": [],
                              "locations": []},
               "ads": [{"name": "...", "format": "single image" | "document", "intro": "", "headline": "",
                        "description": "", "image_text": "", "url": "https://...?utm_...", "cta": "Request demo"}]}]
}
"""

import argparse
import datetime as dt
import json
import os
import sys
from urllib.parse import parse_qs, urlparse

sys.stdout.reconfigure(encoding="utf-8")

LIMITS = {"intro": 600, "headline": 70, "description": 100}
INTRO_SHOWN = 150
ADS_PER_SET = 4
AUD_FAIL, AUD_WARN = 15000, 50000
LOW_SENIORITY = {"entry", "training", "unpaid"}
COLD_LISTS = {"customers", "employees", "competitors"}
OBJECTIVES = {"website": "Website conversions", "leadgen": "Lead generation"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    path = os.path.join(a.folder, "campaign.json")
    if not os.path.exists(path):
        sys.exit(f"No campaign.json in {a.folder}. Write it from plan.md and copy.md first (format in this script's header).")
    c = json.load(open(path, encoding="utf-8"))
    camp = c["campaign"]
    fix, warn = [], []
    print(f"# LinkedIn build check - {camp}\n")
    if c.get("objective") not in OBJECTIVES:
        fix.append(f"objective '{c.get('objective')}' is not website or leadgen")
    start, end = dt.date.fromisoformat(c["start"]), dt.date.fromisoformat(c["end"])
    days = (end - start).days + 1
    daily = sum(float(s["daily_budget"]) for s in c["ad_sets"])
    total = daily * days
    print(f"Objective {OBJECTIVES.get(c.get('objective'), '?')}, {c['start']} to {c['end']} ({days} days), "
          f"{len(c['ad_sets'])} ad set(s), daily budget {daily:g}.")
    ok = abs(total - float(c["brief_budget"])) < 1
    print(f"Budget: {daily:g} x {days} days = {total:,.2f}; brief {float(c['brief_budget']):,.2f}: {'PASS' if ok else 'FIX'}\n")
    if not ok:
        fix.append(f"budget {total:,.2f} is not the brief's {float(c['brief_budget']):,.2f}")
    bar = float(c.get("min_results_week", 10))
    dest = urlparse(c.get("destination", ""))
    rows, names = [], set()
    for s in c["ad_sets"]:
        n = s["name"]
        t, x = s.get("targeting", {}), s.get("exclusions", {})
        size = s.get("audience_size")
        if not size:
            warn.append(f"{n}: audience size unknown - read it in Campaign Manager before launch")
        elif size < AUD_FAIL:
            fix.append(f"{n}: audience {size:,} under {AUD_FAIL:,}")
        elif size < AUD_WARN:
            warn.append(f"{n}: audience {size:,} under {AUD_WARN:,} - watch penetration and fatigue early")
        for key, label in (("audience_expansion", "Audience Expansion"), ("audience_network", "Audience Network"),
                           ("age_gender_language", "age, gender or language targeting")):
            if s.get(key):
                fix.append(f"{n}: {label} is on")
        if t.get("job_function") and t.get("job_titles"):
            fix.append(f"{n}: job function and job titles in one ad set (a person must match both, which shrinks the audience)")
        if t.get("seniority") and not LOW_SENIORITY <= {v.lower() for v in x.get("seniority", [])}:
            fix.append(f"{n}: seniority targeting without Entry, Training and Unpaid excluded")
        if s.get("stage", "cold") == "cold":
            have = COLD_LISTS & {v.lower() for v in x.get("lists", [])}
            if not have:
                fix.append(f"{n}: cold ad set excludes none of customers, employees, competitors")
            elif have != COLD_LISTS:
                warn.append(f"{n}: cold ad set does not exclude {', '.join(sorted(COLD_LISTS - have))}")
        if s.get("rotation", "even") != "even":
            warn.append(f"{n}: rotation is not even at launch (Falco: even for 7-10 days, then automatic)")
        ads = s.get("ads", [])
        if len(ads) != ADS_PER_SET:
            warn.append(f"{n}: {len(ads)} ads, the plan is {ADS_PER_SET}")
        cpr = s.get("expected_cost_per_result")
        wk = float(s["daily_budget"]) * 7 / float(cpr) if cpr else None
        if wk is None:
            warn.append(f"{n}: no expected cost per result - results a week unknown")
        elif wk < bar:
            warn.append(f"{n}: expected {wk:.1f} results a week, under {bar:.0f} (fix in order: fewer ad sets, "
                        "more budget, an objective with more volume)")
        for ad in ads:
            an = ad["name"]
            if an in names:
                fix.append(f"ad name {an} used twice")
            names.add(an)
            for field, lim in LIMITS.items():
                v = ad.get(field, "")
                if len(v) > lim:
                    fix.append(f"{an}: {field} {len(v)} characters, limit {lim}")
            if len(ad.get("intro", "")) > INTRO_SHOWN:
                warn.append(f"{an}: intro {len(ad['intro'])} characters, LinkedIn cuts at about {INTRO_SHOWN}: "
                            "the first 150 must carry the hook and the ask")
            u = urlparse(ad.get("url", ""))
            q = {k: v[0] for k, v in parse_qs(u.query).items()}
            if u.scheme != "https":
                fix.append(f"{an}: URL is not https")
            for k, want in (("utm_source", "linkedin"), ("utm_medium", "paid_social"), ("utm_campaign", camp),
                            ("utm_content", an)):
                if q.get(k) != want:
                    fix.append(f"{an}: {k} is '{q.get(k, '')}', should be '{want}'")
            if c.get("objective") == "website" and (u.netloc, u.path) != (dest.netloc, dest.path):
                fix.append(f"{an}: lands on {u.netloc}{u.path}, the brief's destination is {dest.netloc}{dest.path}")
            rows.append([n, an, ad.get("format", ""), len(ad.get("intro", "")), len(ad.get("headline", "")),
                         len(ad.get("description", "")), len(ad.get("image_text", "").split())])
        print(f"Ad set {n}: {s.get('stage', 'cold')}, daily {float(s['daily_budget']):g}, audience "
              f"{f'{size:,}' if size else 'unknown'}, expected results a week "
              f"{f'{wk:.1f}' if wk is not None else 'unknown'} (bar {bar:.0f}).")
    print()
    print("| Ad set | Ad | Format | Intro chars | Headline chars | Description chars | Image words |")
    print("|---|---|---|---|---|---|---|")
    for r in rows:
        print("| " + " | ".join(str(v) for v in r) + " |")
    print()
    print("## Checks")
    for x in fix:
        print(f"- FIX: {x}")
    for x in warn:
        print(f"- WARN: {x}")
    if not fix and not warn:
        print("- all PASS")
    print()
    if fix:
        print(f"Result: FIX ({len(fix)}). No setup checklist until every FIX is gone: fix campaign.json and run again.")
        sys.exit(1)
    if a.check:
        print("Result: PASS (check only, nothing written).")
        return
    out = os.path.join(a.folder, "setup-checklist.md")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(checklist(c, days, warn))
    print(f"Result: PASS{' with ' + str(len(warn)) + ' WARN' if warn else ''}. Wrote {os.path.basename(out)}: "
          f"1 campaign, {len(c['ad_sets'])} ad set(s), {len(rows)} ads, to set up by hand in Campaign Manager.")


def checklist(c, days, warn):
    L = [f"# Setup checklist - {c['campaign']}", "",
         f"Written by linkedin_build.py from campaign.json. Follow it in Campaign Manager, top to bottom; tick each "
         f"line. Everything is created Paused until the last section. LinkedIn's names: campaign > ad set > ad.", ""]
    L += ["## 1. Before the campaign"]
    for r in c.get("retargeting_audiences", []):
        L.append(f"- [ ] Matched audience created: {r} (it collects only from today)")
    L.append(f"- [ ] {OBJECTIVES[c['objective']]}: '{c.get('conversion', '')}' exists and "
             + ("fires on the real completion (test one conversion)" if c["objective"] == "website"
                else "syncs to the CRM (submit one test lead and find it in the CRM)"))
    for x in c.get("launch_day", []):
        L.append(f"- [ ] {x}")
    L += ["", "## 2. Campaign",
          f"- [ ] Name: {c['campaign']}",
          f"- [ ] Status Paused. Dates {c['start']} to {c['end']} ({days} days).", ""]
    for s in c["ad_sets"]:
        t, x = s.get("targeting", {}), s.get("exclusions", {})
        L += [f"## 3. Ad set {s['name']}",
              f"- [ ] Objective: {OBJECTIVES[c['objective']]}; optimisation goal: "
              f"{'Conversions' if c['objective'] == 'website' else 'Leads'}"
              + (f" ({c.get('conversion')})" if c.get("conversion") else ""),
              f"- [ ] Daily budget {float(s['daily_budget']):g}; bidding: {s.get('bidding', '')}",
              "- [ ] Locations: " + ", ".join(t.get("locations", [])) + " (permanent location, not recent)"]
        for key, label in (("job_function", "Job function"), ("seniority", "Seniority"), ("company_size", "Company size"),
                           ("job_titles", "Job titles"), ("industries", "Industries")):
            if t.get(key):
                L.append(f"- [ ] Target {label}: {', '.join(t[key])}")
        for key, label in (("lists", "Exclude lists"), ("audiences", "Exclude audiences"), ("seniority", "Exclude seniority"),
                           ("job_function", "Exclude job function"), ("job_titles", "Exclude job titles"),
                           ("company_size", "Exclude company size"), ("locations", "Exclude locations")):
            if x.get(key):
                L.append(f"- [ ] {label}: {', '.join(x[key])}")
        L += ["- [ ] Audience Expansion OFF. Audience Network OFF. No age, gender or language targeting.",
              f"- [ ] Audience size Campaign Manager shows: ____ (plan {s.get('audience_size') or 'unknown'}; under 15,000: do what the brief says, or stop and ask)",
              "- [ ] Ad rotation: even, then automatic on the date in plan.md", "",
              f"### Ads in {s['name']} (created Paused, copy exactly as below)"]
        for ad in s.get("ads", []):
            L += [f"- [ ] **{ad['name']}** ({ad.get('format', '')})",
                  f"  - Intro text: {ad.get('intro', '')}",
                  f"  - Headline: {ad.get('headline', '')}",
                  f"  - Description: {ad.get('description', '')}",
                  f"  - Image text: {ad.get('image_text', '')}",
                  f"  - CTA: {ad.get('cta', '')}",
                  f"  - URL: {ad.get('url', '')}"]
        L.append("")
    L += ["## 4. Final launch check (Falco's launch checklist, part 8)",
          "- [ ] Names match campaign.json for campaign, ad sets and ads",
          "- [ ] Audiences, locations, Audience Expansion OFF, bidding as above",
          "- [ ] UTMs on every ad: utm_source=linkedin, utm_medium=paid_social, utm_campaign = campaign, utm_content = ad",
          "- [ ] Budget per ad set as above",
          "- [ ] Even ad rotation on",
          "- [ ] The conversion fires on the real completion, not a button click",
          "- [ ] Every exclusion listed under the ad set is on. Falco also leaves converted leads out everywhere: if the brief does not, ask",
          "- [ ] Then set the campaign, ad sets and ads Active, and tell Claude the launch date", "",
          "## 5. Every day from day 2",
          "- [ ] Read the stop and scale lines in plan.md. Act the day one is met. Add money only on SQLs in the CRM",
          "- [ ] Is it spending? If not, the audience is too small or the bid too low",
          "- [ ] CTR under 0.30% (Falco): an ad or targeting problem",
          "- [ ] Conversions show in Campaign Manager and in the CRM",
          "- [ ] Demographics: irrelevant titles or industries taking budget? Draft the exclusions", ""]
    if warn:
        L += ["## Warnings from the check (accepted at build)"] + [f"- {w}" for w in warn] + [""]
    return "\n".join(L)


if __name__ == "__main__":
    main()
