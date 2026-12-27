---
name: audit-linkedin
description: LinkedIn Ads account audit for a B2B SaaS company, from LinkedIn's own exports plus the CRM. A script computes every number; Claude writes the audit. Ivan Falco's method (his audit checklist with Essential / Preferred / Optional, his common findings, penetration and fatigue rules, the weekly "who you paid for" demographics check) plus the CRM as the judge (form leads that reach the CRM, cost per SQL by campaign, company size of the leads). 21 checks in four groups, each pass, warn, fail or unknown, summary first with one colour per group (no overall score). Use for a first-week LinkedIn account audit, a prospect audit from exports, or a health check before scaling LinkedIn.
---

# audit-linkedin

Method: Ivan Falco, linkedin-ads (MIT + Commons Clause), whole and unchanged in `references/original-falco/linkedin-ads/`. The checks below follow his `knowledge-base/audit-checklist.md` (numbers in brackets, "Falco 3.1"), with his `audience-sizing.md`, `scaling-strategy.md` (penetration), `creative-strategy.md` (fatigue) and `benchmarks.md` (context lines). Commons Clause: nobody may sell his work, or a product or service built mainly on it, consulting included. Read his license before you use this skill in paid work.

Sources on top:
- Our judgement: each ad set is judged on the result its objective asks for, over several weeks, never on one week.
- Rebecca Rae Barton: Lead Gen Form leads must reach the CRM; the CRM is the judge.
- Corey Haines' audit guardrails (`${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/audit-guardrails.md`): pass / fail / unknown / not applicable, coverage apart from health.

Names: LinkedIn's current levels, campaign > ad set > ad. Falco uses the old names; `references/translation.md` maps them.

## Before starting
Read `${CLAUDE_PLUGIN_ROOT}/glossary.md`, `clients/<company>/wiki/context.md` (ICP, offers, stages, `icp_employees`) and `wiki/linkedin.md` (run update-client-context first if it does not exist). linkedin.md holds what the exports cannot show: the audience table per ad set (targeting and exclusions), audience size, Audience Expansion and Audience Network, the Lead Gen Forms and their CRM labels, Insight Tag and website conversions, UTMs. From its Report settings the script reads `audience_sizes`, `min_results_week`, `target_market`, `target_cost_per_sql`, `target_cpl`, `crm_linkedin`, `lead_forms`.

Also read the last `projects/audits/linkedin-audit-*.md` and `projects/reports/linkedin-*.md`, if any.

## Step 0. Intake (one checklist, before any check)
Send once, in one message. Exports go in `raw/performance/linkedin/` as downloaded from Campaign Manager. Screenshots go in `projects/audits/screenshots/` named by group (t-, s-, a-, c-).

Exports (from the 1st of the month 3 months back to yesterday, all campaigns, Active and Paused):
1. Ad performance by day: ad level, time breakdown Daily, with Campaign Name, Ad Set Name, Ad Set Objective, Ad Name, Spent, Impressions, Clicks, Landing Page Clicks, Lead Form Opens, Leads, Conversions.
2. Ad set reach and frequency, last 30 days and last 60 days (two files; reach cannot be added up from daily rows).
3. Professional demographics for the window, by campaign, one file each: job title, job function, seniority, company, company size, industry, location.
4. CRM contacts and deals with source, utm_campaign, Number of Employees and lifecycle stage dates, in `raw/crm/`.

Screenshots that settle what exports and linkedin.md cannot show:
5. Each ad set's Targeting panel (audience, exclusions, Audience Expansion, Audience Network, audience size). Covers A1-A4 when linkedin.md is silent.
6. Account assets > Matched audiences (which retargeting audiences exist, since when). Covers S1.
7. Analyze > Conversion tracking (Insight Tag status, website conversion actions). Covers T3.
8. Lead Gen Form integration status in the CRM or Campaign Manager (sync errors, last sync). Settles T1's cause.
9. The ads as they show in the feed. Covers C5.

Missing data makes the related check `unknown`, never `fail`; list what would settle it.

## Run
From the folder that holds `clients/`:

```
python -I ${CLAUDE_PLUGIN_ROOT}/skills/audit-linkedin/scripts/audit_linkedin.py clients/<company>
```

`--pull-date YYYY-MM-DD` overrides the pull date (default: the day after the ad export ends). The script prints seven sections: 1 structure and spend by ad set, 2 results a week, 3 tracking and the CRM (LinkedIn leads against CRM leads, by month, cost per CRM lead, MQL and SQL, company size of the CRM leads, form labels), 4 audience size, penetration and frequency, 5 who you paid for (demographics), 6 ads (count, age, weekly click-through by ad set and ad), 7 pacing.

Then run the checks group by group with the user: show each group's statuses before the next, and take their corrections before writing the file.

## Statuses
`pass`, `warn`, `fail`, `unknown`, `not_applicable`. Never guess. A check with no evidence is `unknown`. Unknown lowers evidence coverage, never health.

## Judge the account as it is now
Read `projects/optimise/changelog.md` for dated changes before setting a status.
- **Already fixed:** when a problem was fixed inside the window (a dated change, or the export shows the day it stopped), the status follows the data since the fix. The finding still says what it was, when it was fixed and which window numbers it inflates. Too little data since the fix: unknown.
- **Paused or ended:** a campaign or ad set with no spend in the last 30 days of the window sets no warn or fail. What must change before it runs again goes in one "Before a restart" line in its group. A check with nothing else behind it is not_applicable.
- **Mixed tables:** when a table adds live and older campaigns together, use it, and say which campaigns are in it.

## Numbers and bars
- Every number comes from the script. Not in the output = missing. Never compute, re-round or estimate.
- A bar sets a status only when its source is named. Falco's checklist and bars set the status, since his method is the lead; a target in linkedin.md overrides any outside bar. His benchmarks (CTR, CPM, CPC, cost per lead, form fill rate) are context lines, never a status.
- Platform claims are LinkedIn's: "LinkedIn reports 113 leads", never "113 leads".
- Demographics are approximate and hide small values: say "of the impressions LinkedIn shows".
- Demographics come by campaign, not ad set. When a campaign holds ad sets with different targeting, say which ad set the share most likely comes from and why (its targeting in linkedin.md), labelled an inference.

## Checks

### 1. Tracking and signal (first: every number after it depends on it)
- **T1 Form leads reach the CRM** (Rebecca; Falco 1.2, 1.4). Script section 3. Per campaign, LinkedIn leads against CRM leads in the same window. Pass: within 20%. Fail: LinkedIn over the CRM by more than 20% on a campaign with spend (leads paid for that sales never sees). Judge it on the whole window, or since the fix when the sync was fixed inside it (under 20 leads on either side since then: unknown). Show the months only as counts: a month under 20 leads on either side is direction only, never a percentage trend or a break date (small counts). A break needs months of 20+ leads on each side, or a week where one side drops to zero. Its cause needs screenshot 8.
- **T2 UTMs on every ad** (Falco 1.6, Essential). Pass: utm_campaign = campaign name on every ad (section 3: no LinkedIn-source CRM contact without a match) and utm_content = ad name. Warn: campaign only, so the CRM cannot split SQLs by ad set or ad. Fail: CRM contacts from LinkedIn that match no campaign.
- **T3 Insight Tag and website conversions** (Falco 1.1, 1.5, Essential). From linkedin.md or screenshot 7. Pass: tag firing and a website conversion on the demo or sign-up completion. Warn: tag only, no conversion action (no Website Conversions objective possible, no site retargeting by page). Not applicable only when the account will never run site traffic.
- **T4 Form label in the CRM.** Section 3's First Conversion table against `lead_forms`. Pass: each form syncs under its own label. Warn: a form shares a label with a site form (the CRM cannot tell them apart without the UTM).

### 2. Structure and budget
- **S1 Cold and warm split, retargeting audiences built** (Falco 2.1, Essential; his common finding 2). From linkedin.md or screenshot 6. Fail: no retargeting audiences created (they only collect from the day they are created, so every week without them is lost). Warn: audiences exist, no warm campaign.
- **S2 Naming matches targeting** (Falco 2.2, 3.11, Essential). Section 1 names against the audience tables. Fail: a name says one audience and the targeting is another.
- **S3 Results a week** (Falco 2.4, 2.5: 10+ a week per ad set; `min_results_week` overrides). Section 2. Warn under the bar on the last 4 weeks (it warns, never fails). Name the fix: fewer ad sets, more budget per ad set, or an objective with more volume.
- **S4 Cost per SQL by campaign** (the CRM is the judge). Section 3. Pass or fail against `target_cost_per_sql`; no target = unknown, and the finding still compares campaigns with each other, cost per lead against cost per SQL, and the lead to SQL rate. Each campaign on its own objective: a guide is judged on leads and MQLs, a demo on SQLs.
- **S5 Penetration** (Falco, scaling-strategy). Section 4. 30-day under 25% or 60-day under 40% = "raise budget" (warn); 35%+ healthy. Never recommend more budget on an ad set that fails A4 or A5: fix who it reaches first. Over 100% = the audience size in linkedin.md is out of date.

### 3. Targeting (who you paid for)
- **A1 Audience Expansion off** (Falco 3.1; his most common finding). linkedin.md or screenshot 5. Fail: on in a cold ad set.
- **A2 Audience Network off** (Falco 3.2, Essential). Fail: on.
- **A3 Audience size** (under 15k fails, from Falco; under 50k warns, from LinkedIn's help page; Falco 3.7 prefers 100k+). Section 4.
- **A4 Exclusions** (Falco 3.8, 3.9 Essential; 3.12, 3.13). From the audience tables. Fail: a cold ad set excludes none of customers, competitors, employees, converted leads. Warn: some of them. With seniority targeting, Entry, Training and Unpaid excluded (3.12; not applicable with job title targeting).
- **A5 Who you paid for** (Falco: weekly demographic audit, non-negotiable). Section 5 against the ICP in context.md. Fail: a large share of a campaign's impressions on companies outside `icp_employees`, low seniority or functions outside the ICP, and the CRM leads confirm it (section 3, company size of CRM leads). Warn: the demographics show it, the CRM does not. Name the titles, functions and sizes to exclude as a draft list the user applies by hand (LinkedIn has no upload file).
- **A6 Location** (Falco 3.5). Section 5 location against `target_market`. Pass: all spend inside it.
- **A7 No age, gender or language targeting** (Falco 3.3, Essential). Audience tables.

### 4. Ads
- **C1 Four ads per ad set** (Falco 4.7). Section 6, ads live in the last 14 days. Warn under 4.
- **C2 Ad age** (Falco 4.12). Section 6 plus the start dates in linkedin.md (the export cannot see before its first day). Warn: ads live 3+ months. Fail: every ad in the ad set 3+ months old and C3 shows fatigue.
- **C3 Fatigue** (Falco, creative-strategy: click-through down 2+ weeks in a row; frequency over 3 a week = rotate). Section 6's read, per ad set and per ad: fatigue = the last 2 weeks 20%+ under the 4 weeks before them, each week on its own (2 bad weeks in a row) AND a change 20+ points worse than the rest of the account over the same weeks; if the rest of the account also fell 20%+ and the line is not clear of it = account-wide drop (season or market), not fatigue; otherwise one or both signals = watch; under 6 weeks of data = too young; per ad, under 30 clicks a week in the 4 weeks before the last 2, the drop and gap still print, marked "direction only, too few clicks to call": it can be named, never a FIX call on its own. The guards are ours: one noisy week cannot trigger it, a plateau at a floor still counts, and a holiday or market drop across the account is not fatigue. Watch and account-wide drop = warn; account-wide drop is said as such, never as fatigue. One tired ad among four hides inside the ad set's click-through, so a fatigue on one ad is a warn on C3 with the ad named. Frequency (section 4) only supports it: frequency a week over 3, or the 30-day weekly frequency above the 60-day one (rising), on an audience most of which the ad set has already reached, means the same people see the same ads. Name the ad set first ("The ICP demo ad set's click-through fell from 0.61% to 0.41%").
- **C4 Forms** (Falco 4.1, Essential). Each Lead Gen Form ad set uses the form that matches its offer (linkedin.md section 3).
- **C5 Copy and creative** (Falco 4.2-4.6, 4.9-4.11). Unknown without screenshot 9; listed once.

## Context lines (not scored)
CTR against Falco's cold 0.30-0.55% (0.45% LinkedIn average), CPC, CPM, cost per LinkedIn lead against Falco's 50-200 range for Lead Gen Forms (his figures are dollars: say so), form completion against his 8%+, landing page clicks, pacing (section 7). Plain numbers, labelled "context".

## Output
Save to `clients/<company>/projects/audits/linkedin-audit-<pull date>.md` (dated by the data pull). The reader is the client: what to do first, metadata last.
1. **Summary.** A 3-line verdict (the root cause in plain words, the key number), "Do now" (high impact and quick, each under 30 minutes), "Next 30 days", the area summary and evidence coverage (checks judged of checks that apply; 80%+ graded, 60-79% provisional, under 60% no colours).
   - Every "Do now" item opens with the problem in plain words and its number, then the fix.
   - Area summary: one line per group (tracking and signal, structure and budget, targeting, ads) with a colour and the checks behind it. Red if any check fails, yellow if any warns, green if all judged checks pass, grey if only unknowns. No overall score.
   - Every line names its campaign or ad set in the first words, never "the account".
2. **The four questions**, one or two sentences each, with the number that answers it and the campaign or ad set it is about. The first three follow Ivan Falco's weekly order (`knowledge-base/bidding-strategy.md`, Weekly Optimization Checklist: demographics, then ads, then budget and penetration); the fourth is the CRM's.
   - Who saw the ads? (A1 to A7: the share of impressions inside and outside the ICP, and what lets the wrong people in.)
   - Are the ads still working? (C1 to C3: click-through now against before, how many ads are live and how old.)
   - Is the budget in the right place? (S3, S5: results a week and penetration. Never "more budget" for an ad set that fails A4 or A5.)
   - What did the CRM get for the money? (T1, S4: leads that arrived, cost per SQL by campaign.)
   When tracking is red, say first which answers it makes doubtful. An answer whose checks are all unknown says "unknown" and what would settle it.
3. **Findings, by group.** Every warn or fail becomes a finding, ordered by impact then ease, tagged impact and ease (high and quick = "DO NOW"). Each: observation with the script's numbers, diagnosis, recommendation, kept apart. Explain a LinkedIn mechanic in one plain sentence the first time (penetration, Audience Expansion, Lead Gen Form). One "Passing:" line per group. One line above each table saying what it shows.
4. **All checks**, one line each: id, status, evidence.
5. **Context lines.**
6. **Questions for the client.**
7. **About this audit**: company, data window, exports and screenshots received, campaigns, ad sets and ads reviewed, coverage, what would settle each unknown.

Last step, before the user sees the audit: start the paid-os:checker agent on the saved file (give it the file path, this SKILL.md, the client folder, the exact script command that made the numbers, and the playbook rules: `references/original-falco/linkedin-ads/knowledge-base/audit-checklist.md` in this skill's folder, `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/audit-guardrails.md` and `${CLAUDE_PLUGIN_ROOT}/glossary.md`), fix every "wrong" and "no evidence" it returns, then show the user the audit with the checker's list and what you fixed.

Then one line in the client's `log.md`: date, file, the verdict. End with: "Want this as a page for <reader>? (design-document)". Make or publish no page before a yes; if nobody can answer, there is no yes.

## Principles
1. This audits the state of the account, not how it is run day to day (that is report-linkedin and decide-weekly-changes).
2. Observation, diagnosis and recommendation stay separate.
3. Unknown is not fail.
4. The CRM is the judge. LinkedIn's leads are directional until T1 passes.
5. Find the cause before proposing a change, in Falco's weekly order: who saw the ads, then the ads, then budget.
6. Read only. Every change is a draft for a human to apply.
7. Date everything; say how much was reviewed; low volume means low confidence.
