---
name: mine-search-terms
description: Reads a Google Ads search terms export for one client and proposes new negatives and new keywords by theme, with an upload file for Google Ads Editor. A script computes every number; Claude groups the terms into themes. Two kinds of negative, kept apart - wrong intent (jobs, free tools, students, personal money - negative regardless of clicks) and waste (Rebecca's four-condition data rule on cost per lead). Everything else stays "unmeasured", never called waste. Use when someone says "mine search terms", "search terms for <client>", "negatives", "what are we buying on Google", weekly on new or broad campaigns, monthly on stable ones, on a spike or an account takeover. audit-google and decide-weekly-changes call the same script.
---

# mine-search-terms

The search terms report shows what people typed before they clicked. This tool turns it into two lists: searches to block (negatives) and searches to add as keywords. A script does every sum; Claude reads its tables and groups the searches into themes.

Sources, whole and unchanged in `references/`, with their licenses:
- Nick Christensen, google-ads-manager (MIT): search term mining (cluster by words, high cost and no conversions as negative candidates, winners as new exact keywords, a change proposal the user approves). `references/original-nick/google-ads-manager/`.
- Nick Christensen, google-ads-agent-playbook, daily-optimization-workflow.md (MIT): stop-loss defaults, "review a search after 20 to 30 clicks with no conversion, sooner if obviously irrelevant". `references/original-nick/google-ads-agent-playbook/`.
- Rebecca Rae Barton, wasted-spend-finder (MIT): the waste rule (minimum clicks and cost at a multiple of average cost per conversion, by campaign type), the negative themes, the check that no negative blocks a converting search. `references/original-rebecca/wasted-spend-finder/`.
- Corey Haines, in advise-ads (MIT, not copied again): `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/reading-google-ads-data.md` (search terms are a sample: every claim carries clicks disclosed against total clicks; break-even conversion rate; one conversion is noise; "conversions" mixes actions) and `google-search-playbook.md` (the weekly routine: waste, winners, drift).

Their words and ours: `references/translation.md`.

## Read first
- `${CLAUDE_PLUGIN_ROOT}/glossary.md`
- `clients/<company>/wiki/context.md` (ICP, anti-ICP, offers: what a wrong-intent search is for this client) and `wiki/google.md` (structure, Report settings)
- the last `projects/optimise/search-terms-*.md`, if any: what was proposed, and whether it was applied (`projects/optimise/changelog.md`)

## Inputs
In `clients/<company>/raw/performance/google/`, Google's own export format (UTF-16, tab-separated, 2 title rows, a total row):
- `google-search-terms*.csv` - required. The newest one sets the window, usually the last 30 days.
- `google-campaign-daily*.csv` - total clicks for the same window, and cost for cost per lead.
- `google-keyword*.csv` - existing keywords, so a search that is already a keyword is never proposed.
- `google-conversion-actions*.csv` - conversions by campaign, month and action, with "Include in conversions".

In `wiki/google.md`, Report settings:
- `lead_actions` - the conversion actions that are leads (a demo request, a sign up). Everything else counted as a conversion (a page view) inflates the count. Unknown: ask once what each action in the conversion actions export is; until then the run says "threshold from inflated conversions" on every waste line.
- `target_cpa` - target cost per lead. Unknown: the break-even rate uses each campaign's own cost per lead, labelled as a fallback.
- `campaign_naming` - must hold a `theme` field (brand, nonbrand, competitor). A campaign whose name does not say it: `campaign_themes` (`<campaign> = brand; <campaign> = competitor`). In neither, the script marks it unlabelled and asks: get the answer from the user, write it there, run again.

A missing file: give the export instructions below and stop (search terms), or run and read the INCOMPLETE line (the others).

## Run
From the folder that holds `clients/`:

```
python -I ${CLAUDE_PLUGIN_ROOT}/skills/mine-search-terms/scripts/search_terms.py clients/<company>
python -I ${CLAUDE_PLUGIN_ROOT}/skills/mine-search-terms/scripts/search_terms.py clients/<company> --themes clients/<company>/projects/optimise/search-terms-<pull date>-themes.json
```

The pull date is the day after the window ends (data to Oct 25 = 2026-10-26), like the reports. `--pull-date YYYY-MM-DD` overrides it. `--top N` sets the rows in the unmeasured and word tables.

### Pass 1: candidates
The script prints, per campaign, clicks disclosed against total clicks, lead conversions against all counted, cost per lead action, the waste bar and the break-even basis. Then six lists, one line per search and campaign (repeated rows in the export are added up):
1. **Wrong intent** - pattern hits (jobs, free tools, students and learning, personal money, do it yourself). Candidates only.
2. **Waste** - all four conditions: 0 conversions; clicks at or above the minimum (brand 50, non-brand and competitor 25); cost at or above cost per lead action x the multiplier (brand 2x, non-brand and competitor 3x); and enough clicks that the break-even rate would have produced one conversion.
3. **Unmeasured** - 0 conversions, not waste, with the conditions it fails.
4. **Winners** - 2+ conversions, not a keyword, not a close variant of one. Then "converted once" (noise, watch) and close variants (Google already serves them through the keyword).
5. **Drift** - phrase or broad searches that share no word with any keyword in their ad group.
6. **Word table** - words and two-word phrases across searches that are not keywords, by cost.

### Claude writes themes.json
Save as `projects/optimise/search-terms-<pull date>-themes.json`, next to the read. Group the searches into themes, each with a kind:
- `intent` - wrong intent. Read the client's ICP, anti-ICP and offers first: for a client with a free plan "free trial" is buying intent; for one that sells to students, "students" is not a negative. Negative regardless of clicks, labelled "by intent, no data needed".
- `waste` - only searches the script listed under Waste.
- `drift` - searches from list 5 that belong to no ad group: a negative, or tighten the keyword's match type (say which in `why`, the script only handles the negative).

Negative text: the shortest words that block the theme and nothing else. Phrase match by default; exact for one search; broad only when every word must be there in any order and no buying search holds them all. Campaign level by default; ad group level only to stop two ad groups competing for the same search. A negative can list several campaigns.

```
{"themes": [{"theme": "Jobs and careers", "kind": "intent", "why": "...",
   "negatives": [{"text": "jobs", "match": "phrase", "level": "campaign",
                  "campaigns": ["<campaign>", "<campaign>"]}]}],
 "keywords": [{"text": "...", "match": "phrase", "campaign": "<campaign>",
               "ad_group": "<ad group>", "from": "<the search>"}]}
```

New keywords: winners only, in the ad group whose theme they match (not the broad catch-all), phrase or exact.

### Pass 2: check and upload file
The script works out which searches each negative would have blocked in this window and lists them by name. FIX lines, and no upload file until they are gone:
- a negative blocks a converting search, an existing keyword, or a search with a buying word (trial, demo, pricing, price, quote, buy, purchase)
- a waste negative blocks a search that is not waste (relabel it intent, or narrow it)
- a new keyword already exists, or its ad group is not in the keyword export

Fix themes.json and run pass 2 again until Checks is clean. Blocking a converting search on purpose (its conversion is likely a non-lead action, say a page view): only when the user decides it, with `"accept_converting": "<reason>"` on that negative. Checks then prints it as ACCEPTED with the reason, and the read repeats it. Then it writes `projects/optimise/search-terms-<pull date>-upload.csv`.

## Write the read
`clients/<company>/projects/optimise/search-terms-<pull date>.md`, in this order:
1. **TL;DR** - 3 lines at most: what the negatives block (cost and share of the campaign's search term cost, from Totals), whether any search is waste on data, the one thing to do.
2. **What the data can say** - clicks disclosed against total clicks per campaign; which conversion actions are counted and whether they are leads (the conversion actions export); the break-even basis. Search term conversions are Google's own and include every counted action; the CRM is the judge.
3. **New negatives, by kind** - wrong intent first ("by intent, no data needed"), then waste ("threshold from inflated conversions" where the script says so), then drift. Per theme: the script's table and its blocked searches copied as they are, plus one line of why.
4. **New keywords** - the script's table, with the note on conversions.
5. **Watch** - unmeasured searches and themes worth a look next run (from the word table and "converted once"), each with what would make it a call: clicks or cost still needed.
6. **Checks** - the script's Checks section copied.
7. **Numbers** - pass 1 and pass 2 output, pasted unchanged.

Then one line in the client's `log.md`: date, file, what was proposed. The user applies the upload file; once it is applied, one row per campaign in `projects/optimise/changelog.md` (decide-weekly-changes keeps the log).

End with one line: "Want this as a page for <reader>? (design-document)". Make or publish no page before a yes; if nobody can answer, there is no yes.

## Rules
- Never compute, round differently or estimate a number. Not in the script output = missing.
- Every claim about what a campaign buys carries the disclosed share ("of the 911 clicks Google discloses, out of 911").
- Never call a search waste unless the script lists it under Waste. Wrong intent is its own kind, never mixed into waste totals.
- One conversion is noise. A winner needs 2+; say when its conversions include non-lead actions.
- Read only. The upload file is a draft; the user imports it in Google Ads Editor and posts it.

## Export instructions (give once, when a file is missing)
In Google Ads, Reports or the table views, download as CSV (Google's format, leave it as it is). Window: search terms the last 30 days; the rest from the 1st of the month 3 months back to yesterday. Save in `raw/performance/google/`, named by type and dates (`google-search-terms_YYYY-MM-DD_YYYY-MM-DD.csv`).
- Search terms (Insights and reports > Search terms): Search term, Match type, Added/Excluded, Campaign, Ad group, Clicks, Impr., CTR, Avg. CPC, Cost, Conv. rate, Conversions, Cost / conv. No filter on clicks (Corey: an unfiltered pull keeps the impression-only searches).
- Campaign by day: Campaign, Day, Clicks, Cost, Conversions (plus the impression share columns for audit-google).
- Keywords: Keyword, Match type, Campaign, Ad group, Keyword status.
- Conversion actions by campaign and month (segment by Conversion action): Campaign, Month, Conversion action, Conversion category, Include in conversions, Conversions, All conv.

## Upload file
Columns `Campaign`, `Ad group`, `Keyword`, `Criterion Type`, read by Google Ads Editor's CSV import (Account > Import > From file). Criterion Type: `Campaign Negative Phrase|Exact|Broad` (ad group blank), `Negative Phrase|Exact|Broad` (ad group level), `Phrase|Exact|Broad` for new keywords. Column names from Google's CSV column reference (support.google.com/google-ads/editor, "CSV file columns"; the Type column also reads "Criterion type"). Not yet tried on a real import: check the preview on the first one.
