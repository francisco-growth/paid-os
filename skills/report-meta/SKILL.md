---
name: report-meta
description: "Meta performance report for a B2B SaaS client from Ads Manager exports: weekly, monthly or any date range. A script computes every number; Claude writes a short internal read (what moved, why, one HOLD / FIX / TEST / INVESTIGATE call per line that moved, budget pacing, the CRM next to Meta) and a second agent checks it. Use when someone says \"weekly report\", \"monthly report\", \"how did <client> do\", or asks a performance question by campaign, ad set, ad, audience, format or concept. Which creative won or is tired: that is analyse-creative."
---

# report-meta

Numbers come from the script, never from the model. Facts, hypotheses and missing data stay apart. A source that is missing is marked INCOMPLETE and the rest still runs. The CRM is its own lane next to Meta, never joined to it.

## Before starting
1. Find the client: `clients/<company>/`. The script reads `wiki/context.md`, section 11, then `wiki/meta.md`, section 5, on top. The lines and their exact names are in `${CLAUDE_PLUGIN_ROOT}/skills/update-client-context/templates/report-settings.md`. If `meta.md` is missing, write it from that skill's channel file template with the Meta lines, values marked unknown, and ask for `kpis` only.
2. Check `raw/performance/meta/` holds a `meta-ad*.csv`: the one Meta export, ad level, by day. If not, give the export instructions below and stop.
3. Check `raw/crm/` for `crm-contacts*.csv` and `crm-deals*.csv`. If missing, the read still runs and the CRM lane says INCOMPLETE. Offer the CRM export instructions once.
4. Check `raw/budget/` holds `budget_YYYY-MM.csv` for the month being read. If missing, the read still runs and pacing says INCOMPLETE. Give the budget sheet instructions once.

## Run
From the folder that holds `clients/`:

```
python -I ${CLAUDE_PLUGIN_ROOT}/skills/report-meta/scripts/meta_report.py clients/<company> weekly
python -I ${CLAUDE_PLUGIN_ROOT}/skills/report-meta/scripts/meta_report.py clients/<company> monthly
python -I ${CLAUDE_PLUGIN_ROOT}/skills/report-meta/scripts/meta_report.py clients/<company> custom --start YYYY-MM-DD --end YYYY-MM-DD --by <campaign|adset|ad|naming field, or several separated by commas> [--campaign <exact name>]
python -I ${CLAUDE_PLUGIN_ROOT}/skills/report-meta/scripts/meta_report.py clients/<company> check
```

- `weekly`: the last full week against the week before, plus the trend. `monthly`: the last full month against the month before, plus the trend. A daily or mid-week look: `custom` on the last 7 days.
- `check` says whether the export is usable (ad level, no duplicate rows, no missing days). `--today YYYY-MM-DD` sets the reference day (default today). `--top N` sets how many ads are listed.
- A question the reads do not cover: say so. Never compute the answer in chat.

## Write the read
An internal read for the person who runs the account. Sections 1-5 fit on one screen. Save to `projects/reports/meta-<weekly|monthly|custom>-YYYY-MM-DD.md`, in this order:

1. **TL;DR** - 4 lines at most, plain words, at most two money or percentage figures per line; counts (SQLs, leads) do not count towards the two.
   - The number: with a CRM lane, cost per Meta SQL against target, or its 4-week average (monthly: the month before). Without one, the main event's cost per result against target or baseline, in one comparison ("Cost per demo request 2x baseline: EUR 240 vs 120"), taken from the ad set table.
   - Pacing: "on pace" in one line, or the off-pace row with its number.
   - Call: the overall call and the one thing to do now.
   - Question: the one thing a colleague, manager or client can answer that would change the call. It must be specific to what the data shows. Drop the line if there is none.
2. **What moved** - a table copied from the script's overall table: metric, last week, 4-week avg, vs avg. Each event keeps its own two lines (count, cost per result); never add events up or write one CPA for the account. Monthly has no overall table of that shape: copy the script's month table instead. Then 2-4 bullets on the lines that moved, from "Lines that moved", grouped when they are the same movement. With a CRM lane: the script's "Meta vs CRM" table copied as is, then one bullet on the CRM by source. If the script printed "CRM leads by ad": the Last 4 weeks table (monthly: the Last month table) copied as is, then one line on the share of demo leads inside the ICP company size, by ad. An ad marked low volume gets no verdict.
3. **Why it moved** - the operating check (`${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/operating-check.md`), on the overall numbers first, then on each moved group. Ask in order and stop at the first real cause: did spend move, did traffic change, did conversions change (with a CRM lane, also: did lead quality change), did creative fatigue, did the landing page break, did tracking break. Then:
   - Facts: only what the script shows, each with its number.
   - Hypotheses: each labelled with what would confirm it (a breakdown, a check in Ads Manager, a question to the client).
   - Missing: what would change the call. The exports cannot answer landing page or tracking: mark them MISSING unless the client says otherwise.
4. **Calls** - one overall, then one per moved group: HOLD, FIX, TEST or INVESTIGATE, with one line of why. Name each line by its level and its real name from the data, never a nickname.
   - INVESTIGATE beats everything: when the data is in doubt, no performance call.
   - FIX names the problem and the fix. TEST names the hypothesis, the metric, and the number that would change the call. HOLD says why, and what would change it.
   - No fixed waits and no automatic stop rules. One bad week is acted on the day it shows: find the cause and recommend. Where a playbook says wait, still say what you see now.
   - A threshold is a recommendation: give the count behind it and how sure we are. Low volume (under `min_conversions`) does not block a call.
   - No call moves money on its own: a budget, bid or status change is a draft for approval.
5. **Pacing** - weekly: the script's pacing table copied as is. Every row on pace: one line, "on pace". A row under 90% or over 110%: a FIX call with the number and the daily budget that lands on plan, from the Needed per day column. A failed check (rows do not add up, a live campaign with no budget row, a budget row with no spend) is a FIX on the sheet, not on the account. Monthly: the script's Budget close table, one line per row that closed under or over, and the budgets proposed for next month, which a person types into the new sheet once approved.
6. **Last read's calls** - from `log.md`: each call, done or not, and what happened since. First read: say so.
7. **Numbers** - the script's output pasted unchanged.

**Creative lines** (weekly and monthly, only when `ad_naming` has a `concept` part): also run analyse-creative (monthly with the month's first and last day as `--start` and `--end`) and copy its Result lines unchanged, per campaign, under a `## Creative` heading placed before Numbers. The full creative read is analyse-creative's own file; never judge a concept or a tired ad from this script's tables.

Then add one line to the client's `log.md`: date, file, each call.

## The second pair of eyes
Before the user sees the read, start the paid-os:checker agent on the saved file. Give it:
- the file path, this SKILL.md and the client folder
- the exact script command that made the numbers, with `--today` set to the day you used
- the rules: `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/operating-check.md`, `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/meta-rules.md`, `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/meta-decision-system.md` and `${CLAUDE_PLUGIN_ROOT}/glossary.md`. meta-rules.md comes first where they differ.

Fix every "wrong" and "no evidence" it returns, then show the user the read with the checker's list and what you fixed. A number the script printed is never edited.

## The page
End with one line: "Want this read as a page for <reader>? (design-document)" Make or publish no page before a yes; if nobody can answer, there is no yes. The page leaves out section 7 Numbers.

## Rules
- Never calculate, round differently or estimate a number. If a number is not in the script output, it is missing.
- Each named conversion is its own event. Never add two events together, never divide spend by a sum of events, never write "CPA" for the account when it holds more than one event.
- A cost per result marked * sits on a line that holds several events (a mixed campaign, the account): direction only. Quote the cost per result from the ad set or ad table.
- Under `min_conversions` a cost per result is marked low volume: read it with its count, next to CPM, CTR and cost per landing page view. A few conversions on a new ad can be a real early signal.
- "Overall" means everything in the files, whether that is one campaign or the whole account.
- Days the script notes as "no campaign running" are not missing data: name them under Missing, to confirm in Ads Manager, and they do not change the call.
- A cross-file check that fails, a period marked INCOMPLETE, or the event check's CHECK TRACKING line goes first in the TL;DR, and the call is INVESTIGATE.
- Pacing: a campaign with a brief is paced over its own days in the month (the script reads the brief's dates). Never propose a budget change from a pace number that ignores the campaign's start or end.
- The script's Signal and Moved columns are inputs, not calls. Claude makes the call after the check.
- Before a new client's numbers are trusted, reconcile one week against Ads Manager within about 1% (spend, impressions, link clicks, conversions) and note it in `log.md`.
- Platform conversions are not pipeline. Say so when the call is about scaling spend.
- The CRM decides how many leads, SQLs and pipeline there are; Meta only explains where they came from. Never add Meta conversions to CRM numbers.
- Spend and SQLs do not line up week to week. Show cost per Meta SQL for the week next to the 4 weeks, and say how sure you are.
- The CRM under-credits Meta: leads that lose their UTM land in Direct or Organic, and Original Traffic Source credits only the first touch. Always list it under Missing.
- Nothing is changed in the account from a read.

## Export instructions (give these when inputs are missing)
**Meta Ads Manager.** Save one report, CSV, summary row off, attribution unchanged: level Ads, breakdown By time > Day, from the 1st of the month 3 months back to yesterday. Save as `meta-ad-daily_<start>_<end>.csv` in `raw/performance/meta/`.

Columns: Campaign name, Ad set name, Ad name, Amount spent, Impressions, Link clicks, Landing page views, Results, Result indicator, and one column per conversion named in `kpis`. For the creative read and the audit add Frequency, 3-second video plays and ThruPlays. Re-pull it whole each time. This is the only Meta export: the script builds campaign and ad set numbers from it.

**CRM.** Two CSV exports, same window as the Meta export. The column names come from section 11 (HubSpot's defaults; another CRM changes only those lines).
1. **Contacts** with a create date in the window: create date, traffic source, source detail, lifecycle stage, date became SQL. For the campaign read and leads by ad, add the UTM campaign, the UTM content (the ad name), first conversion and number of employees. Save as `crm-contacts_<start>_<end>.csv` in `raw/crm/`.
2. **Deals** with a create date in the window: create date, amount, deal stage, traffic source, source detail. Save as `crm-deals_<start>_<end>.csv` in `raw/crm/`.

If the client keeps `utm_source` in its own property, point `crm_source` at it and set `crm_meta` to the values it uses. Check on the first real account which values the CRM gives Meta traffic.

**Budget sheet.** One sheet per client, one tab per month, saved as CSV in `raw/budget/budget_YYYY-MM.csv`. Columns: Channel, Campaign, Monthly budget, then Spent to date, Expected to date, Pace, Projected month-end, Needed per day, left empty. One row per campaign with Channel = Meta and the campaign name exactly as in Ads Manager, plus a row with Campaign = TOTAL. Monthly budget is the only number a person types. The script computes the rest on each run and never writes to the sheet.

## Sources
- The script, the pacing and the CRM lane: our own method.
- Corey Haines, [marketingskills](https://github.com/coreyhaines31/marketingskills) (MIT): the check order and the one-call decision (`operating-check.md`), the decision system for Meta, and reconciling a platform with a CRM (his attribution skill). His license is in `references/original-corey/`.
- Nick Christensen, [weekly-ops-review](https://github.com/nickyc1/weekly-ops-review) (MIT): the one-page shape with TL;DR, a 4-week average and last week's calls. His license is in `references/original-nick/`.
