---
name: report-linkedin
description: "LinkedIn Ads performance report for a B2B SaaS client from Campaign Manager exports plus the CRM: weekly, monthly or any date range. A script computes every number, by campaign and ad set, each on its own objective; Claude writes a short internal read (what moved, why, one HOLD / FIX / TEST / INVESTIGATE call per line that moved, penetration, pacing, the CRM as the judge) and a second agent checks it. Use when someone says \"LinkedIn report\", \"weekly report\" or \"monthly report\" for a LinkedIn account, \"how did LinkedIn do\", or asks a LinkedIn performance question by campaign or ad set."
---

# report-linkedin

Numbers come from the script, never from the model. Facts, hypotheses and missing data stay apart. A source that is missing is marked INCOMPLETE and the rest still runs. Names: campaign > ad set > ad; `${CLAUDE_PLUGIN_ROOT}/skills/audit-linkedin/references/translation.md` maps the sources' old names.

## Before starting
1. Find the client: `clients/<company>/`. Read `${CLAUDE_PLUGIN_ROOT}/glossary.md`, `wiki/linkedin.md` and `wiki/context.md`. The script reads `wiki/context.md`, section 11, then `wiki/linkedin.md`, section 5, on top. The lines and their exact names are in `${CLAUDE_PLUGIN_ROOT}/skills/update-client-context/templates/report-settings.md`. No `linkedin.md`: run update-client-context first.
2. Check `raw/performance/linkedin/` holds `linkedin-ad-performance-daily*.csv`. If not, give the export instructions below and stop. Missing reach or demographics exports: the read still runs and those sections say unknown or STALE.
3. Check `raw/crm/` for `crm-contacts*.csv` and `crm-deals*.csv`. If missing, the CRM lines say INCOMPLETE.
4. Check `raw/budget/` holds `budget_YYYY-MM.csv` with LinkedIn rows for the month being read. If missing, pacing says INCOMPLETE.
5. Read the newest `projects/audits/linkedin-audit-*.md`: its open fixes (form sync, exclusions, Audience Expansion, retargeting audiences) are what this week's calls check first.

## Run
Run the script with `python -I`, from the folder that holds `clients/`:

```
python -I ${CLAUDE_PLUGIN_ROOT}/skills/report-linkedin/scripts/report_linkedin.py clients/<company> weekly
python -I ${CLAUDE_PLUGIN_ROOT}/skills/report-linkedin/scripts/report_linkedin.py clients/<company> monthly
python -I ${CLAUDE_PLUGIN_ROOT}/skills/report-linkedin/scripts/report_linkedin.py clients/<company> custom --start YYYY-MM-DD --end YYYY-MM-DD [--campaign <exact name>] [--by ad]
python -I ${CLAUDE_PLUGIN_ROOT}/skills/report-linkedin/scripts/report_linkedin.py clients/<company> check
```

`--today YYYY-MM-DD` sets the reference day (default today). `--by ad` (custom with --campaign) adds the campaign's ads; close-campaign uses it. `check` says whether the ad export is usable (no duplicate ad-days, no gaps, every ad set's days) and gives LinkedIn's results against CRM leads over the whole file. Any question the reads do not cover: add a mode to the script, never compute the answer in chat.

The script prints, for weekly: data coverage (and whether the reach and demographics exports cover the same days), file check, tracking (LinkedIn against the CRM, last 4 weeks against the 4 before), the scorecard by campaign (last week, week before, 4-week average), the CRM lane, the 8-week trend with SPLIT weeks, by ad set (results a week against the bar), lines that moved, ads (live count, age, click-through by week, the fatigue read, each ad last week against the 4 before), penetration and frequency, who you paid for, pacing. Monthly: the same by month, with the budget close instead of pacing.

## Write the read
Internal read for the operator. Concise: sections 1-5 fit on one screen. Save to `projects/reports/linkedin-<weekly|monthly|custom>-<pull date>.md` (dated by the data pull: the day after the data ends), in this order:

1. **TL;DR** - 4 lines at most, plain words, at most two money or percentage figures per line; counts (SQLs, leads) do not count towards the two.
   - The number: each demo campaign's cost per SQL on the last 4 weeks (monthly: the month) against target, else against the period before; a guide campaign's cost per CRM lead and MQLs. With the low volume mark when the script prints one.
   - Pacing: "on pace" in one line, or the off-pace row with its number.
   - Call: the overall call and the one thing to do this week.
   - Question: the one thing a colleague, manager or client can answer that would change the call. Drop it if there is none.
2. **What moved** - by campaign. For each campaign a short table copied from the script's scorecard: spend, CTR, the result on its own objective and its cost (LinkedIn's), CRM leads, share in ICP size, SQLs, cost per SQL, with every period column the script printed (weekly: last week, week before, 4-week average; monthly: each month and the change against the month before). Never add campaigns up; never write one cost per lead for the account. Then 2-4 bullets on the lines that moved, from "Lines that moved". Then the CRM lane table copied as is.
3. **Why it moved** - in this order, per campaign that moved (diagnose before you touch):
   - Tracking: LEAD GAP or SPLIT in the script. A LEAD GAP means LinkedIn's cost per lead flatters the campaign: read cost per CRM lead.
   - Who you paid for: the demographics summary (under ICP size, over, low seniority, outside the market) and the top functions and titles. When the demographics do not cover the read period, say so and use the CRM's share in ICP size as the check.
   - Ads: the fatigue read and the ads that fell most against their 4 weeks before; live ads under 4.
   - Budget: penetration and results a week. "Raise budget" only on an ad set whose demographics are clean (Falco's rule; audit-linkedin S5).
   - Facts: only what the script shows, each with its number. Hypotheses: each labelled with what would confirm it (the form sync log, a demographics re-pull for the week, a question to the client). Missing: what would change the call.
4. **Calls** - one overall, then one per campaign or ad set that moved: HOLD, FIX, TEST or INVESTIGATE, with one line of why. Name each line by its level and real name (Ad set eu_slg_demo_finance-mgr+_51-500).
   - LEAD GAP (whole file) goes first in the TL;DR with both counts and the window; the call is INVESTIGATE (the form sync or the Insight Tag), or FIX when the cause is named.
   - SPLIT for a week: say it with the week and both counts; the call is INVESTIGATE.
   - Fatigue: FIX with the ad set, or the ad when only one ad reads fatigue, and its click-through numbers; the fix is new ads in that ad's place (fix an ad before you stop the ad set). The rule runs per ad set and per ad: one tired ad among four hides inside the ad set's click-through. A line reads fatigue only when its drop is 20+ points worse than the rest of the account over the same weeks; "account-wide drop (season or market), not fatigue" is a HOLD with the rest of the account's change, never new ads. Under 30 clicks a week per ad, the ad's drop and gap print marked "direction only, too few clicks to call": name it in Why if it matters, never a FIX call on its own; the call stays at ad set level.
   - Who you paid for: FIX with the draft exclusion list (titles, functions, seniority, company sizes) a person applies by hand. LinkedIn has no upload file.
   - Results a week under the bar on the last 4 weeks: name the fix in order - fewer ad sets, more budget on one, or an objective with more volume.
   - Low volume (under `min_conversions`) does not block a call. Say the count next to the cost.
   - No call moves money on its own: a budget, bid, targeting or status change is a draft for decide-weekly-changes.
5. **Pacing** - weekly: the script's pacing table copied as is; every row on pace = one line. A row under 90% or over 110%: a FIX with the number and Needed per day, unless the ad set's demographics are not clean (fix who it reaches first). Monthly: the Budget close table and the budgets proposed for next month, which a person types into the new sheet once approved.
6. **Penetration** - one line per ad set from the script: 30-day and 60-day penetration and Falco's read. STALE when the reach exports do not end on the data's last day.
**Creative lines** (weekly and monthly, only when `ad_naming` in linkedin.md has a `concept` part): also run the whole analyse-creative skill with `--channel linkedin` (monthly: `--start` is the month's first day, `--end` its last day or the last day of data when the month is incomplete). Save its read to `projects/reports/` first, then copy its Result lines unchanged, per campaign, under a `## Creative` heading placed before Numbers, and name that file under the heading. No saved creative read: no Creative lines. The full creative read is analyse-creative's own file; never judge a concept or a tired ad from this script's tables.

7. **Last week's calls** - from `log.md`: each call, done or not, and what happened since. First LinkedIn read: say so.
8. **Numbers** - the script's output pasted unchanged. A figure from a second run (a custom read, say) goes in the read only with that run's command and its output pasted here too.

Then add one line to the client's `log.md`: date, file, each call.

## The second pair of eyes
Before the user sees the read, start the paid-os:checker agent on the saved file. Give it:
- the file path, this SKILL.md and the client folder
- the exact script command that made the numbers, with `--today` set to the day you used
- the rules: `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/operating-check.md`, `scaling-strategy.md` and `creative-strategy.md` in `${CLAUDE_PLUGIN_ROOT}/skills/audit-linkedin/references/original-falco/linkedin-ads/knowledge-base/`, and `${CLAUDE_PLUGIN_ROOT}/glossary.md`. This SKILL.md comes first where they differ (no fixed waits, no automatic stop rules).

Fix every "wrong" and "no evidence" it returns, then show the user the read with the checker's list and what you fixed. A number the script printed is never edited.

## The page
End with one line: "Want this read as a page for <reader>? (design-document)" Make or publish no page before a yes; if nobody can answer, there is no yes. The page leaves out section 8 Numbers.

## Rules
- Never calculate, round differently or estimate a number. Not in the script output = missing.
- Every number by campaign or ad set, each on its own objective. A guide is judged on leads and MQLs, a demo on SQLs. No account-wide total, except the TOTAL row in pacing.
- Platform claims are LinkedIn's: "LinkedIn reports 9 leads", never "9 leads". The CRM decides how many leads and SQLs there are.
- SQLs are counted by the date they became SQL, leads by create date. Spend and SQLs do not line up week to week: show cost per SQL for the week next to the 4 weeks, and say how sure you are.
- No fixed waits and no automatic stop rules. One bad week is acted on the day it shows: find the cause and recommend. Where a playbook says wait, still say what you see now.
- A threshold is a recommendation: give the count behind it and how sure we are.
- A cross-file check that fails or a period marked INCOMPLETE goes first in the TL;DR. A CRM file that ends before the window does is named there with its date.
- Days the script notes as "no campaign running" are not missing data: name them under Missing, to confirm in Campaign Manager, and they do not change the call.
- Small counts: under 20 leads on either side, LinkedIn against the CRM is direction only. Show the counts, never a percentage trend between windows ("widened from X% to Y%"), never a break date. The lead gap is judged on the whole file (the script's "whole file" column). A SPLIT week is a question for that week, not a break date.
- Demographics are approximate and hide small values: "of the impressions LinkedIn shows". They come by campaign, not ad set: when a campaign holds ad sets with different targeting, say which ad set the share most likely comes from and why (its audience table in linkedin.md), labelled an inference.
- Falco's benchmarks (CTR, CPM, CPC, cost per lead, form completion) are context, never a call on their own; his figures are dollars.
- Fatigue is click-through, not frequency: frequency only supports a fatigue read. CRM leads outside ICP size are always split: under (smaller companies) and over (larger), from the CRM lane's two columns.
- Before a new client's numbers are trusted, reconcile one week against Campaign Manager within about 1% (spend, impressions, clicks, leads) and note it in log.md.

## Export instructions (give these when inputs are missing)
In Campaign Manager, Analyze, from the 1st of the month 3 months back to yesterday, all campaigns, Active and Paused, downloaded as CSV (leave it as downloaded), saved in `raw/performance/linkedin/` with the window in the name:

1. **Ad performance by day**: ad level, time breakdown Daily, with Campaign Name, Ad Set Name, Ad Set Objective, Ad Name, Spent, Impressions, Clicks, Landing Page Clicks, Lead Form Opens, Leads, Conversions. Save as `linkedin-ad-performance-daily_<start>_<end>.csv`.
2. **Ad set reach and frequency**, last 30 days and last 60 days to yesterday. Save as `linkedin-adset-reach-30d_<start>_<end>.csv` and `-60d_`.
3. **Professional demographics, by campaign, for the last full week** (weekly read; the month for a monthly read): job title, job function, seniority, company size, location (industry and company optional). Save as `linkedin-demographics-<facet>_<start>_<end>.csv`. The script picks the file whose window matches the read; with only the 3-month file it says so.

Re-pull them whole each time. **CRM.** Two CSV exports, same window. The column names come from section 11 (HubSpot's defaults; another CRM changes only those lines).
1. **Contacts** with a create date in the window: create date, traffic source, source detail, original source drill-down, lifecycle stage, date became MQL, date became SQL, first conversion, number of employees, UTM campaign, UTM content. Save as `crm-contacts_<start>_<end>.csv` in `raw/crm/`.
2. **Deals** with a create date in the window: create date, amount, deal stage, UTM campaign. Save as `crm-deals_<start>_<end>.csv` in `raw/crm/`.

The ads must carry utm_campaign = the LinkedIn campaign name (and utm_content = the ad name); audit-linkedin checks it.

**Budget sheet.** One sheet per client, one tab per month, saved as CSV in `raw/budget/budget_YYYY-MM.csv`. Columns: Channel, Campaign, Monthly budget, then Spent to date, Expected to date, Pace, Projected month-end, Needed per day, left empty. One row per campaign with Channel = LinkedIn and the campaign name exactly as in Campaign Manager, plus a row with Campaign = TOTAL. Monthly budget is the only number a person types. The script computes the rest on each run and never writes to the sheet.

A FIX and every other call is a draft. Nothing is changed in the account from a read.

## Sources
- The script, the CRM lane and the pacing: our own method. Each ad set judged on its own objective is our rule.
- Ivan Falco, linkedin-ads (MIT with the Commons Clause): the weekly checks, penetration, fatigue and the demographics check. His files and license are in `${CLAUDE_PLUGIN_ROOT}/skills/audit-linkedin/references/original-falco/`.
- Corey Haines, [marketingskills](https://github.com/coreyhaines31/marketingskills) (MIT): the check order and the one-call decision. His license is in `references/original-corey/`.
- Nick Christensen, [weekly-ops-review](https://github.com/nickyc1/weekly-ops-review) (MIT): the one-page shape with TL;DR, a 4-week average and last week's calls. His license is in `references/original-nick/`.
- Learned from: Canberk Beker's free LinkedIn Ads course (https://www.adconversion.com/course/linkedin-ads-103). Nothing from it is reproduced here.
