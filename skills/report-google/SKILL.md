---
name: report-google
description: "Google Search performance report for a B2B SaaS client from Google Ads exports plus the CRM: weekly, monthly or any date range. A script computes every number, split by campaign theme (brand apart); Claude writes a short internal read (what moved, why, one HOLD / FIX / TEST / INVESTIGATE call per line that moved, budget pacing, the CRM as the judge) and a second agent checks it. Use when someone says \"Google report\", \"weekly report\" or \"monthly report\" for a Google account, \"how did Google do\", or asks a Google performance question by theme or campaign."
---

# report-google

Numbers come from the script, never from the model. Facts, hypotheses and missing data stay apart. A source that is missing is marked INCOMPLETE and the rest still runs.

## Before starting
1. Find the client: `clients/<company>/`. The script reads `wiki/context.md`, section 11, then `wiki/google.md`, section 5, on top. The lines and their exact names are in `${CLAUDE_PLUGIN_ROOT}/skills/update-client-context/templates/report-settings.md`. If `google.md` is missing, write it from that skill's channel file template with the Google lines, values marked unknown, and ask for `lead_actions` only.
2. Check `raw/performance/google/` holds `google-campaign-daily*.csv` and `google-conversion-actions*.csv` by day. If not, give the export instructions below and stop. A conversion actions export by month still runs, but every lead action line for a part month says INCOMPLETE.
3. Check `raw/crm/` for `crm-contacts*.csv` and `crm-deals*.csv`. If missing, the read still runs and the CRM lines say INCOMPLETE. Offer the CRM export instructions once.
4. Check `raw/budget/` holds `budget_YYYY-MM.csv` with Google rows for the month being read. If missing, pacing says INCOMPLETE. Give the budget sheet instructions once.
5. Look for the latest `projects/optimise/search-terms-*.md` (mine-search-terms). The script quotes its TL;DR. When it is over a week older than the read, offer to run mine-search-terms first.

## Run
From the folder that holds `clients/`:

```
python -I ${CLAUDE_PLUGIN_ROOT}/skills/report-google/scripts/report_google.py clients/<company> weekly
python -I ${CLAUDE_PLUGIN_ROOT}/skills/report-google/scripts/report_google.py clients/<company> monthly
python -I ${CLAUDE_PLUGIN_ROOT}/skills/report-google/scripts/report_google.py clients/<company> custom --start YYYY-MM-DD --end YYYY-MM-DD [--campaign <exact name> [--by adgroup]]
python -I ${CLAUDE_PLUGIN_ROOT}/skills/report-google/scripts/report_google.py clients/<company> check
```

- `weekly`: the last full week against the week before and the 4 weeks before that, plus the trend. `monthly`: the last full month against the month before, plus the trend. A daily or mid-week look: `custom` on the last 7 days.
- `check` says whether the exports are usable (no duplicate rows, no missing days, the two files agree on counted conversions). `--today YYYY-MM-DD` sets the reference day (default today).
- `--by adgroup` (custom with `--campaign`) adds the campaign's ad groups from the keyword export. That export is one total for its whole window, so the table covers the campaign's days inside it, not `--start` and `--end`.
- If a note starts with ASK, ask the user whether that campaign is brand, nonbrand or competitor, write the answer in `campaign_themes` and run again. No answer: it stays `unlabelled`.
- A question the reads do not cover: say so. Never compute the answer in chat.

## Write the read
An internal read for the person who runs the account. Sections 1-5 fit on one screen. Save to `projects/reports/google-<weekly|monthly|custom>-<pull date>.md` (dated by the data pull: the day after the data ends), in this order:

1. **TL;DR** - 4 lines at most, plain words, at most two money or percentage figures per line; counts (SQLs, leads) do not count towards the two.
   - The number: non-brand cost per SQL over the last 4 weeks (monthly: the month) against target, or against the period before, with the count ("Non-brand EUR 804 per SQL over 4 weeks, 4 SQLs, low volume"). Competitor next to it when it moved. Brand only when it broke.
   - Pacing: "on pace" in one line, or the off-pace row with its number.
   - Call: the overall call and the one thing to do now.
   - Question: the one thing a colleague, manager or client can answer that would change the call. It must be specific to what the data shows. Drop the line if there is none.
2. **What moved** - by theme, brand last and apart. For each theme a short table copied from the script's scorecard: spend, each lead action and its cost, impression share, lost to rank, lost to budget, CRM leads, SQLs, cost per SQL, with every period column the script printed (weekly: last week, week before, 4-week average; monthly: each month and the change against the month before). Never add the themes up; never write one cost per lead for the account. Then 2-4 bullets on the lines that moved, from "Lines that moved". Then the script's "The CRM is the judge" table copied as is, weekly and monthly.
3. **Why it moved** - the operating check (`${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/operating-check.md`), per theme that moved. Ask in order and stop at the first real cause: did spend move, did traffic change, did conversions change (lead actions, then lead quality: SQLs against Google's lead actions), did the landing page break, did tracking break. Then visibility: which loss is bigger, rank or budget.
   - A theme that loses to both: name the bigger loss as the reason, with its number and its fix ("rank is the bigger loss (55%), fix landing pages before adding budget"). Never recommend budget when rank is the bigger loss.
   - Any LOSING TO BUDGET flag in the script is named with its number, however small.
   - Budget is the bigger loss: the fix depends on cost per SQL against target (no target: against the period before, with the count). Good: propose more budget. Not good: lower bids, or narrow keywords, locations or hours until the budget covers what is left.
   - Rank is the bigger loss but budget is lost too: fix the weak part and narrow keywords, locations or hours; no extra budget.
   - Facts: only what the script shows, each with its number.
   - Hypotheses: each labelled with what would confirm it (the keyword export's Quality Score, the search terms, a check in Google Ads, a question to the client).
   - Missing: what would change the call. Landing page and tag health are MISSING unless the client says otherwise.
4. **Calls** - one overall, then one per theme or campaign that moved: HOLD, FIX, TEST or INVESTIGATE, with one line of why. Name each line by its level and its real name from the data.
   - INVESTIGATE beats everything: when the data is in doubt, no performance call.
   - SPLIT in the script (a week where Google lead actions and CRM leads differ by 3+ and one side is under half the other) is a tracking question for that week: say it in the TL;DR with the week and both counts, and the call is INVESTIGATE.
   - CHECK TRACKING in the script, or a failed cross-file check, goes first in the TL;DR and the call is INVESTIGATE, or FIX when the cause is named (a page view counted: "make Pricing page view secondary").
   - FIX names the problem and the fix. TEST names the hypothesis, the metric, and the number that would change the call. HOLD says why, and what would change it.
   - No fixed waits and no automatic stop rules. One bad week is acted on the day it shows: find the cause and recommend. Where a playbook says wait, still say what you see now.
   - A threshold is a recommendation: give the count behind it and how sure we are. Low volume (under `min_conversions`) does not block a call.
   - No call moves money on its own: a budget, bid, match type or status change is a draft for approval.
5. **Pacing** - weekly: the script's pacing table copied as is. Every row on pace: one line, "on pace". A row under 90% or over 110%: a FIX with the number and the daily budget from Needed per day, unless rank is that theme's bigger loss: then say so with its number and the fix. A failed check (rows do not add up, a live campaign with no budget row, a budget row with no spend) is a FIX on the sheet, not on the account. Monthly: the script's Budget close table and the budgets proposed for next month, which a person types into the new sheet once approved.
6. **Search terms** - one line from the script's quote: the wrong-intent cost and share, the date of the read, and whether its upload file was applied (from `projects/optimise/changelog.md`). No read yet: say so.
7. **Last read's calls** - from `log.md`: each call, done or not, and what happened since. First Google read: say so.
8. **Numbers** - the script's output pasted unchanged.

Then add one line to the client's `log.md`: date, file, each call.

## The second pair of eyes
Before the user sees the read, start the paid-os:checker agent on the saved file. Give it:
- the file path, this SKILL.md and the client folder
- the exact script command that made the numbers, with `--today` set to the day you used
- the rules: `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/operating-check.md`, `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/google-search-playbook.md`, `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/reading-google-ads-data.md` and `${CLAUDE_PLUGIN_ROOT}/glossary.md`. This SKILL.md comes first where they differ (no fixed waits, no stopping rule, no outside benchmarks).

Fix every "wrong" and "no evidence" it returns, then show the user the read with the checker's list and what you fixed. A number the script printed is never edited.

## The page
End with one line: "Want this read as a page for <reader>? (design-document)" Make or publish no page before a yes; if nobody can answer, there is no yes. The page leaves out section 8 Numbers.

## Rules
- Never calculate, round differently or estimate a number. If a number is not in the script output, it is missing.
- Every number by campaign theme. Brand is always reported apart and never sets the overall call on its own. No account-wide total, except the TOTAL row in pacing.
- Counted conversions are lead actions only (`lead_actions`). Each lead action is its own line with its own cost. Their sum is a count, never divided into spend. Google's Conversions column is quoted only in the tracking section.
- Platform claims are Google's: "Google reports 4 demo requests", never "4 leads". The CRM decides how many leads and SQLs there are.
- SQLs are counted by the date they became SQL, leads by create date. Spend and SQLs do not line up week to week: show cost per SQL for the week next to the 4 weeks, and say how sure you are.
- Visibility is weighted by eligible impressions. A share Google shows as "> 90%" or "< 10%" is a range. "< 10%" cannot confirm a loss to budget: the text says "Google shows under 10%".
- No outside benchmarks, the ranges in the playbook included. Cost per SQL and cost per lead action are read against the target in `google.md`; with no target, and for every other number, against the client's own earlier periods. The one fixed rule: any confirmed loss to budget is a problem.
- Days the script notes as "no campaign running" are not missing data: name them under Missing, to confirm in Google Ads, and they do not change the call.
- A cross-file check that fails or a period marked INCOMPLETE goes first in the TL;DR.
- Pacing: a campaign with a brief is paced over its own days in the month (the script reads the brief's dates). Never propose a budget change from a pace number that ignores the campaign's start or end.
- The script's Moved column and statuses are inputs, not calls. Claude makes the call after the check.
- Before a new client's numbers are trusted, reconcile one week against Google Ads within about 1% (cost, clicks, impressions, lead actions) and note it in `log.md`.
- The CRM under-credits Google when UTMs drop (gclid-only clicks, redirects): the script prints the CRM contacts with a Google source that match no campaign. Always list it under Missing.
- Nothing is changed in the account from a read.

## Export instructions (give these when inputs are missing)
In Google Ads, Reports, from the 1st of the month 3 months back to yesterday, Enabled and Paused campaigns, downloaded as CSV in Google's own format (leave it as downloaded), saved in `raw/performance/google/`. Re-pull both whole each time.

1. **Campaign by day**: Campaign, Day, Campaign status, Campaign type, Bid strategy type, Budget, Clicks, Impr., CTR, Avg. CPC, Cost, Conversions, Cost / conv., All conv., Search impr. share, Search lost IS (rank), Search lost IS (budget), Search top IS, Search abs. top IS. Save as `google-campaign-daily_<start>_<end>.csv`.
2. **Conversion actions by campaign and day** (segment by Conversion action and Day): Campaign, Day, Conversion action, Conversion category, Include in conversions, Conversions, All conv. Save as `google-conversion-actions_<start>_<end>.csv`.

The keyword, ad, location and search terms exports are audit-google's and mine-search-terms'; this read needs only the keyword one, and only for `--by adgroup`.

**CRM.** Two CSV exports, same window. The column names come from section 11 (HubSpot's defaults; another CRM changes only those lines).
1. **Contacts** with a create date in the window: create date, traffic source, source detail, lifecycle stage, date became SQL, UTM campaign. Save as `crm-contacts_<start>_<end>.csv` in `raw/crm/`.
2. **Deals** with a create date in the window: create date, amount, deal stage, UTM campaign. Save as `crm-deals_<start>_<end>.csv` in `raw/crm/`.

The final URLs must carry utm_campaign = the Google campaign name; audit-google checks it.

**Budget sheet.** One sheet per client, one tab per month, saved as CSV in `raw/budget/budget_YYYY-MM.csv`. Columns: Channel, Campaign, Monthly budget, then Spent to date, Expected to date, Pace, Projected month-end, Needed per day, left empty. One row per campaign with Channel = Google and the campaign name exactly as in Google Ads, plus a row with Campaign = TOTAL. Monthly budget is the only number a person types. The script computes the rest on each run and never writes to the sheet.

## Sources
- The script, the visibility maths, the pacing and the CRM lane: our own method, built on Google's impression share figures.
- Corey Haines, [marketingskills](https://github.com/coreyhaines31/marketingskills) (MIT): the weekly scorecard, how to read Google Ads data, the check order and the one-call decision. His license is in `references/original-corey/`.
- Nick Christensen, [weekly-ops-review](https://github.com/nickyc1/weekly-ops-review) (MIT): the one-page shape with TL;DR, a 4-week average and last week's calls. His license is in `references/original-nick/`.
- Learned from: Silvio Perez, [AdConversion](https://www.adconversion.com). Nothing of his is reproduced here.
