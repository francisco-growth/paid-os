---
name: audit-google
description: Google Search account audit for a B2B SaaS company, from Google's own exports plus the CRM. A script computes every number; Claude writes the audit. Three questions instead of benchmarks - is the money working (cost per SQL by theme, from the CRM), what stops us getting more (lost to budget or to rank), why do ads rank low (Google's own ratings of ads and pages) - plus tracking checks, location, landing pages and the search terms through mine-search-terms. 24 checks in five groups, each pass, warn, fail or unknown, summary first with one colour per group (no overall score). Use for a first-week Google account audit, a prospect audit from exports, or a health check before scaling Google.
---

# audit-google

Method: three questions, each answered from a named source.

| Question | Checks | Built on |
|---|---|---|
| Is the money working? | B1 to B4 | The client's CRM and targets. Brand, non-brand and competitor kept apart: Corey's account structure, Rebecca G-ST5 |
| What stops us getting more? | V1 to V3 | Google's [impression share](https://support.google.com/google-ads/answer/2497703) and its [lost to budget and lost to rank](https://support.google.com/google-ads/answer/7103314). Which one to fix: Corey's scorecard diagnostic |
| Why do ads rank low? | K1, L2 | Google's [Quality Score](https://support.google.com/google-ads/answer/6167118) parts and [how to fix each](https://support.google.com/google-ads/answer/6167130). Limits: Rebecca G-KW3 to G-KW6, G-SE11 |

Tracking (T1 to T7) comes before the three, because every answer depends on it. The other checks name their source in their own line.

Sources:
- Corey Haines (MIT, in advise-ads, read in place): `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/reading-google-ads-data.md` (search terms are a sample, "conversions" mixes actions, small numbers), `audit-guardrails.md` (pass / fail / unknown / not applicable, coverage apart from health), `google-search-playbook.md` (bidding by conversion volume, broad match test, structure).
- Rebecca Rae Barton, google-ads (MIT), whole and unchanged in `references/original-rebecca/google-ads/`: only the checks Google's exports can judge. Her other checks need the account's settings and are listed once as unknown.
- mine-search-terms: its script, called by path, for the search terms.
- Learned from: Silvio Perez (AdConversion, https://www.adconversion.com). Nothing from his audit is reproduced here.

Their words and ours: `references/translation.md`.

## Before starting
Read `${CLAUDE_PLUGIN_ROOT}/glossary.md`, `clients/<company>/wiki/context.md` (ICP, offers, stages) and `wiki/google.md` (run update-client-context first if it does not exist). From google.md Report settings the script reads:
- `campaign_naming` with a `theme` field (brand, nonbrand, competitor), and `campaign_themes` for the campaigns whose name does not say it (`<campaign> = brand; <campaign> = competitor`). The script never guesses: a campaign in neither is `unlabelled` and its note starts with ASK. Ask the user, write the answer in `campaign_themes`, run again, then judge the themes. No answer: that campaign's theme checks are unknown.
- `lead_actions`: the conversion actions that are leads. Unknown: ask once which of the actions in the conversion actions export are leads.
- `target_cost_per_sql`, `target_cpa`: unknown means the CRM check is shown, not scored.
- `target_market` (for example Europe): unknown means the location check is unknown.

Also read the last `projects/optimise/search-terms-*.md`, if any, and `projects/audits/google-audit-*.md` (what was found last time).

## Step 0. Intake (one checklist, before any check)
Send once, in one message. Exports go in `raw/performance/google/` in Google's own format (leave it as downloaded). Screenshots go in `projects/audits/screenshots/` named by group (t-, b-, v-, k-, l-).

Exports (from the 1st of the month 3 months back to yesterday, Enabled and Paused campaigns):
1. Campaign by day: Campaign, Day, Campaign status, Campaign type, Bid strategy type, Budget, Clicks, Impr., CTR, Avg. CPC, Cost, Conversions, Cost / conv., All conv., Search impr. share, Search lost IS (rank), Search lost IS (budget), Search top IS, Search abs. top IS.
2. Keywords: Keyword, Match type, Campaign, Ad group, Keyword status, Clicks, Impr., Cost, Conversions, Quality Score, Landing page exp., Exp. CTR, Ad relevance.
3. Conversion actions by campaign and day (segment by Conversion action and Day; report-google reads the same file): Campaign, Day, Conversion action, Conversion category, Include in conversions, Conversions, All conv.
4. Location (matched location, country): Location, Campaign, Clicks, Impr., Cost, Conversions.
5. Ads: Ad status, Campaign, Ad group, Ad type, Ad strength, headlines, descriptions, Final URL, Clicks, Impr., Cost, Conversions.
6. Search terms, last 30 days, no filter on clicks (mine-search-terms' instructions).
7. CRM contacts and deals with source, utm_campaign and lifecycle stage dates, in `raw/crm/`.

Screenshots that settle what exports cannot show:
8. Goals > Conversions > Summary, each action opened: primary or secondary, counting, click window, attribution model, enhanced conversions. Covers T5, T6.
9. Data manager or Goals > Uploads: offline conversion imports from the CRM. Covers T4.
10. Admin > consent settings or the CMP: Consent Mode v2 for EU traffic. Covers T7.
11. Each campaign's Settings: Networks, Locations (Presence or Presence or interest), Budget (shared or own). Covers L3, B3.
12. Tools > Shared library > Negative keyword lists, with the campaigns each applies to. Covers K2.
13. Assets table at campaign level: sitelinks, callouts, structured snippets, images. Covers L4.

Data window: the overlap of all exports (the script prints it). Missing data makes the related check `unknown`, never `fail`; list what would settle it.

## Run
From the folder that holds `clients/`:

```
python -I ${CLAUDE_PLUGIN_ROOT}/skills/audit-google/scripts/audit_google.py clients/<company>
```

`--pull-date YYYY-MM-DD` overrides the pull date (default: the day after the campaign window ends). `--no-search-terms` skips section 11. The script prints eleven sections: 1 conversion actions, 2 budget by theme, 3 CRM, 4 UTMs, 5 visibility, 6 why ads rank low, 7 match types, 8 bid strategy, 9 location, 10 landing pages, 11 search terms (mine-search-terms pass 1; only the campaign block when a read for this pull exists).

If no search terms read exists for this pull, run mine-search-terms in full first (its two passes and its read), then audit: the wrong-intent share (K4) comes from that read.

Then run the checks group by group with the user: show each group's statuses before the next, and take their corrections before writing the file.

## Statuses
`pass`, `warn`, `fail`, `unknown`, `not_applicable`. Never guess. A check with no evidence is `unknown`. Unknown lowers evidence coverage, never health (Corey's guardrails).

## Judge the account as it is now
Read `projects/optimise/changelog.md` for dated changes before setting a status.
- **Already fixed:** when a problem was fixed inside the window (a dated change, or the export shows the day it stopped), the status follows the data since the fix. The finding still says what it was, when it was fixed and which window numbers it inflates. Too little data since the fix: unknown.
- **Paused or ended:** a campaign or ad set with no spend in the last 30 days of the window sets no warn or fail. What must change before it runs again goes in one "Before a restart" line in its group. A check with nothing else behind it is not_applicable.
- **Mixed tables:** when a table adds live and older campaigns together, use it, and say which campaigns are in it.

## Numbers and bars
- Every number comes from the script or from the mine-search-terms read. Not in the output = missing. Never compute, re-round or estimate.
- Judge by the three questions, not by benchmarks: is the money working (B1, B2), what stops us getting more (V1 to V3), why do ads rank low (K1, L2). Spend share, impression share and lost to rank are described, never passed or failed against an outside level.
- A limit sets a status only when its source is named: the client's target in google.md, Rebecca's rules of thumb, Corey's conditions, or the rule below. Every other number stays a context line.
- Any confirmed loss to budget is a fail, however small: the budget is spread over more searches than it can pay for.
- Bounds: Google writes some shares as "> 90%" or "< 10%". These are ranges. The script prints a range. "< 10%" cannot confirm a loss to budget: the status is unknown and the text says "Google shows under 10%".
- Visibility across days and campaigns: eligible impressions = impressions / impression share; a theme's impression share = total impressions / total eligible; lost to rank and lost to budget are weighted by eligible impressions. Never a plain average of shares.
- Platform claims are Google's: "Google reports 605 conversions", never "605 leads".

## Checks

### 1. Tracking and signal (first: every number after it depends on it)
- **T1 Counted actions are leads.** Script section 1. Pass: every action with Include in conversions = Yes is in lead_actions. Fail: a non-lead action (a page view, a scroll, a click) is counted and is a large share of counted conversions; smart bidding then optimises for it. Warn: a non-lead action is counted but under 10% of counted. Unknown: lead_actions unknown. A demo click listed in lead_actions as a last resort (`playbooks/signals.md`, section 4) is a warn, not a fail: say which lead action it should move back to, and when.
- **T2 Google conversions against the CRM.** Script section 3. Per campaign, Google conversions (all counted and lead actions only) next to CRM leads and SQLs. Pass: lead conversions and CRM leads within about 20% of each other and counted conversions not far above them. Fail: counted conversions run several times the CRM leads (the gap is the measurement problem; name its cause from T1). Warn: a gap with no cause in the data.
- **T3 UTMs on final URLs.** Script section 4. Pass: every ad's final URL carries utm_campaign = its campaign name (the CRM join key). Fail: missing on ads with spend.
- **T4 CRM outcomes sent back to Google.** Offline conversion import of SQLs or opportunities. Screenshot 9, else google.md section 3. Corey: the single highest-impact move in a B2B Google account.
- **T5 Enhanced conversions** (Rebecca G-CT2). Screenshot 8.
- **T6 Attribution and conversion window** (Rebecca G-CT5, G-CT7): data-driven attribution, a click window that fits the sales cycle in context.md. Screenshot 8.
- **T7 Consent Mode v2 for EU traffic** (Rebecca G-CT4). Not applicable when no EU traffic. Screenshot 10.

### 2. Budget and themes
- **B1 Is the money in the right place.** Script sections 2, 3 and 5 together. A theme's share of spend is never good or bad by itself. Warn: a non-brand or competitor theme with a lower cost per SQL loses to budget while a dearer one keeps its spend (say both costs and both SQL counts). Pass: no such gap. Unknown: no CRM data, or no theme with SQLs to compare. Brand is left out of the comparison: its searches already know the company, so its cost per SQL is always low.
- **B2 Cost per SQL by theme** (the CRM is the judge). Script section 3. Pass or fail against target_cost_per_sql; no target = unknown, and the finding still compares the themes with each other and with lead to SQL rates. SQLs come weeks after the click: read the whole window.
- **B3 Independent budgets** (Corey). Each campaign has its own daily budget. Script section 2 shows the amounts; a shared budget only shows on screenshot 11. Equal amounts across campaigns = warn until checked.
- **B4 Pacing.** Spend against the budget sheet, script section 2. Context unless the budget sheet sets a target; a theme far under budget while lost to budget is high is a finding (budget not the real cap).

### 3. Visibility: what stops us getting more
Script section 5, by theme, one check each: **V1 Non-brand**, **V2 Competitor**, **V3 Brand**.
- **Fail:** any confirmed loss to budget, however small.
- **Warn:** no loss to budget confirmed, rank is the bigger loss, and K1 or L2 names a cause in that theme.
- **Pass:** lost to budget is 0, and no K1 or L2 cause behind the rank loss.
- **Unknown:** Google shows lost to budget only as "under 10%" and nothing above applies.

The bigger loss decides the order of the fixes. Rank: fix the weak part from K1, the page or the bid first, and never recommend budget. Budget: look at the theme's cost per SQL against target (no target: against the other themes, with the counts). Good, raise the budget. Not good, lower bids or narrow keywords, locations or hours until the budget covers what is left. When a theme loses to both, say both, bigger one first. When rank is the bigger loss but budget is lost too, fix the weak part and narrow keywords, locations or hours; no extra budget.

### 4. Keywords and search terms
- **K1 Why ads rank low** (Rebecca G-KW3 to G-KW6, by theme because brand's high scores hide a weak non-brand). Script section 6. Google rates each keyword's ad relevance, expected CTR and landing page against other advertisers on the same search. Limits on the share rated below average: ad relevance and expected CTR pass under 20%, fail over 35%; landing page pass under 15%, fail over 30%. Fail: non-brand or competitor is over a fail limit, or one of the 20 keywords with the most spend scores 4 or less. Warn: a warn on either. A "low count" group can warn but not fail on its own. The weakest part is the cause to name, and Google's page on [using Quality Score](https://support.google.com/google-ads/answer/6167130) gives the fix for each part. Never split it by match type: Google scores a keyword on exact searches of it, so the match type does not change the score. Quality Score is a diagnostic, not a KPI (Google): never report an account average.
- **K2 Broad match** (Corey). Script section 7. Pass when the campaign has 30+ lead conversions a month, smart bidding and a negative list; otherwise warn, at any share of spend, never fail. "None seen" for negatives is not proof: screenshot 12 settles it, and wrong-intent searches served (K4) are evidence of a thin list.
- **K3 Bid strategy against volume** (Corey). Script section 8, on lead conversions a month. Warn when a conversion strategy runs on a count that is mostly non-lead actions, or a target is set on fewer than 30 a month. Brand on Target impression share and competitor on Maximize clicks are fine when deliberate: ask before warning.
- **K4 Wrong-intent search cost** (Rebecca G-WS4, measured as mine-search-terms' wrong intent share of each campaign's search term cost). Under 5% pass, 5-15% warn, over 15% fail. From the search terms read's TL;DR.
- **K5 Clicks disclosed** (Rebecca G-WS7, Corey). Share of clicks with a search term shown: over 60% pass, 40-60% warn, under 40% fail (limited optimisation, not an account fault).
- **K6 Zero-conversion keywords** (Rebecca G-WS8). Over 100 clicks and 0 conversions: none pass, 1-3 warn, more fail. Script section 7.

### 5. Location and landing pages
- **L1 Spend outside the target market.** Script section 9. Pass: none or trivial with conversions. Warn: spend outside target_market with 0 conversions. The fix is screenshot 11's location option (Presence) plus exclusions.
- **L2 Landing page message match** (Rebecca G-SE11, Corey). Script section 10. Pass: each non-brand and competitor ad group lands on a page about its theme. Warn: non-brand on the home page. Open the page before judging its content (Corey).
- **L3 Location option and networks** (Rebecca G-ST11, G-ST12). Presence only, Search Partners and Display off unless deliberate. Screenshot 11.
- **L4 Ads and assets.** Ad strength from script section 10 (any Poor = warn, Rebecca G-AD4), sitelinks and callouts from screenshot 13 (unknown without it).

## Context lines (not scored)
CTR, cost per click, conversion rate, impression share, top share, spend share by theme and by match type, location cost per conversion, pacing. Plain numbers, labelled "context".

Your own benchmarks (optional). Private folder: `${user_config.private_folder}`
- If that line shows a real folder and `<private folder>/skills/audit-google/references/benchmarks.md` exists, add one short table "Against outside benchmarks" here, each number next to its benchmark and the source's name. It never changes a status, a colour or a priority.
- If the line is empty, still shows a `${...}` placeholder, or the file is not there, skip the table and say nothing.
- Never write the private folder's path or file names in a client's files.

## Output
Save to `clients/<company>/projects/audits/google-audit-<pull date>.md` (dated by the data pull, like the reads). The reader is the client: what to do first, metadata last.
1. **Summary.** A 3-line verdict (the root cause in plain words, the key number), "Do now" (high impact and quick, each under 30 minutes), "Next 30 days", the area summary and evidence coverage (checks judged of checks that apply; 80%+ graded, 60-79% provisional, under 60% no colours shown).
   - Every "Do now" item opens with the problem in plain words and its number, then the fix. Example: "Google counts pricing page views as leads (605 reported against 170 real), so bidding chases page views. Fix: make Pricing page view a secondary action."
   - Area summary: one line per group (tracking and signal, budget and themes, visibility, keywords and search terms, location and landing pages) with a colour and the checks behind it. Red if any check fails, yellow if any warns, green if all judged checks pass. Unknown checks are shown grey and never count toward the colour; a group with only unknowns is grey. No single overall score, no pass / warn / fail totals.
   - Every visibility and Quality Score line names its theme in the first words ("Non-brand loses 56.5% to rank"), never "the account" or a bare "lost to rank", so a reader never mistakes a non-brand problem for brand.
2. **The three questions**, one short answer each with its number: is the money working, what stops us getting more, why do ads rank low. When tracking is red, say first which answers it makes doubtful.
3. **Findings, by group** (tracking and signal, budget and themes, visibility, keywords and search terms, location and landing pages). Every warn or fail becomes a finding, ordered by impact then ease, tagged impact (high, medium, low: effect on SQLs and on what Google optimises for) and ease (quick under 30 minutes, medium a day or two, hard needs a rebuild or other teams); high and quick = "DO NOW". Each: observation with the script's numbers, diagnosis, recommendation, kept apart. Explain a Google mechanic in one plain sentence the first time (impression share, lost to rank, Quality Score). One "Passing:" line per group. Show the script's tables where they carry the finding, with one line above each table saying what it shows.
4. **All checks**, one line each: id, status, evidence.
5. **Context lines.**
6. **Questions for the client** - what would change a status or a priority.
7. **About this audit**: company, data window, exports and screenshots received, campaigns, keywords and ads reviewed, coverage, what would settle each unknown, and Rebecca's checks not judged here (settings, assets, PMax) in one line.

Last step, before the user sees the audit: start the paid-os:checker agent on the saved file (give it the file path, this SKILL.md, the client folder, the exact script command that made the numbers, and the playbook rules: `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/google-search-playbook.md`, `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/reading-google-ads-data.md` and `${CLAUDE_PLUGIN_ROOT}/glossary.md`), fix every "wrong" and "no evidence" it returns, then show the user the audit with the checker's list and what you fixed.

Then one line in the client's `log.md`: date, file, the verdict. End with: "Want this as a page for <reader>? (design-document)". Make or publish no page before a yes; if nobody can answer, there is no yes.

## Principles
1. This audits the state of the account, not how it is run day to day.
2. Observation, diagnosis and recommendation stay separate.
3. Unknown is not fail. A bound that does not settle a check is unknown.
4. The CRM is the judge. Google's conversions are directional until T1 and T2 pass.
5. Every claim about search terms carries the share of clicks disclosed.
6. Read only. Every change is a draft for a human to apply.
7. Date everything; say how much was reviewed; low volume means low confidence.
