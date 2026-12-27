---
name: audit-meta
description: Meta Ads account audit for a B2B SaaS company. One intake checklist, then 23 checks in three groups (tracking and signal, structure and targeting, creative), each pass / warn / fail / unknown, judged against the company's own targets, summary first with findings tagged by impact and ease. Use for a first-week account audit, a prospect audit from an export, or a health check before scaling.
---

# audit-meta

Adapted from thatrebeccarae/claude-marketing `facebook-ads` (MIT, Rebecca Rae Barton). Her full original is in her repo (https://github.com/thatrebeccarae/claude-marketing, `skills/facebook-ads`); her license is in `references/original-rebecca/`. Most checks are hers, kept or adapted for B2B. The B2B logic (signal, identity, targeting, objective fit, creative) comes from my own Meta and measurement playbooks.

## Before starting
Read `clients/<company>/wiki/context.md` and `wiki/meta.md` (run update-client-context first if they do not exist). Need: meta.md sections 1 (access), 3 (events, CRM feedback, attribution window) and 4 (targets and baselines); context.md sections 3 (business goals) and 4 (stages, trusted attribution source). A client with no meta.md has these in context.md sections 2, 3 and 4.

## Step 0. Intake (one checklist, before any check)
No live account access needed. Send this checklist once, in one message, before scoring anything. Screenshots can be pasted in chat or dropped in a folder; save them to `clients/<company>/projects/audits/screenshots/` named by check group (t-, s-, c-). Exports go in `raw/performance/meta/`.

Data:
1. Ads Manager export, ad level by day, from the 1st of the month 3 months back, saved in `raw/performance/meta/`. It is the file report-meta reads; its columns are in `${CLAUDE_PLUGIN_ROOT}/skills/report-meta/SKILL.md`, Export instructions, with Frequency.
2. CRM export if it exists: contacts and deals with source, lifecycle stage dates and amount.

Events Manager (Data sources > the pixel / dataset):
3. Overview, event list with the search box cleared: Used by, Integration, Event match quality, Total events. Covers T1-T4, T8.
4. The optimisation event opened: Event match quality tab (customer information parameters) and Data freshness. Covers T5, T6, T10.
5. Diagnostics tab, all active issues. Covers T2, T3, T5.
6. Business settings > Brand safety > Domains: verified status. Covers T7.

Ads Manager:
7. Ad set level table with Delivery, Attribution setting, Results, Cost per result, Budget columns. Covers T9, S2, S3.
8. Each live ad set in edit view: Conversion section (event, performance goal, cost goal), Audience section, Placements section. Covers S1, S4-S7.
9. Each live ad in edit view: creative setup (media per placement, Related media, Advantage+ creative enhancements) and the preview, plus the URL parameters in Tracking. Covers C1, C2, C4, C5, T11.
10. Audiences page: customer exclusion lists with last-updated date. Covers S7.
11. Landing page URL(s). Covers C4.

Data window: use only the dates that all exports cover. If they differ, audit the overlap and say so. Anything missing makes the related check `unknown`, not `fail`. List what would settle it.

## Step 1. Numbers (the script, before any check)
From the folder that holds `clients/`:

```
python -I ${CLAUDE_PLUGIN_ROOT}/skills/report-meta/scripts/meta_report.py clients/<company> audit [--start YYYY-MM-DD --end YYYY-MM-DD]
```

It prints spend, clicks, CTR, CPM, CPC, daily frequency, hook rate, first and last delivery day, results and cost per result by campaign, ad set, ad, concept, format and style, results per week by ad set, concepts with zero results after 2x target, and the fatigue table. The conversions and targets come from `wiki/meta.md` section 5 (lines in `${CLAUDE_PLUGIN_ROOT}/skills/update-client-context/templates/report-settings.md`).
- Every sum, ratio and count in the audit comes from this output. Never add, divide or estimate in chat.
- A number the script does not print is missing. If the export cannot be read, say why and mark the checks that need it `unknown`.
- Concepts or execution types that the ad names do not carry: list which ads you put in each group and show each ad's own line from the script. Add them up only to settle the 2x target line, and mark that figure "added by hand".

## Step 2. The checks
Then run the checks section by section with the user: tracking and signal, structure and targeting, creative. Show each section's statuses before the next one, and take their corrections before writing the file.

## Statuses
`pass`, `warn`, `fail`, `unknown`, `not_applicable`. Never guess. A check with no evidence is `unknown`.

## Judge the account as it is now
Read `projects/optimise/changelog.md` for dated changes before setting a status.
- **Already fixed:** when a problem was fixed inside the window (a dated change, or the export shows the day it stopped), the status follows the data since the fix. The finding still says what it was, when it was fixed and which window numbers it inflates. Too little data since the fix: unknown.
- **Paused or ended:** a campaign or ad set with no spend in the last 30 days of the window sets no warn or fail. What must change before it runs again goes in one "Before a restart" line in its group. A check with nothing else behind it is not_applicable.
- **Mixed tables:** when a table adds live and older campaigns together, use it, and say which campaigns are in it.

## Numbers and benchmarks
A number is judged only against a target or baseline in `wiki/meta.md` section 4 (or `wiki/context.md` section 3 for a client with no meta.md). No target means `unknown`. Optionally show an outside benchmark (e.g. benchmarketing.org), labelled "directional, not a target", and never let it set a status. Do not apply thresholds from other sources. The only numbers fixed in this skill are Meta's own mechanics (the signal floor and the budget rule below).

## Checks

### 1. Tracking and signal (look at this first)
- **T1 Optimisation event.** Per campaign: the deepest event that clears volume and latency, with at least 30 events a week per ad set (Meta ~50 is ideal), or an earlier signal when volume is short. Fail: a shallow proxy that fills the account with cheap low-quality actions, or below the floor with no earlier signal.
- **T2 CRM events used and valued.** Events Manager "Used by" is not empty (empty means the loop is theatre) and events carry value, not just binary leads. Check Diagnostics for "Custom events blocked": under core setup restrictions, custom CRM events may never be usable. Not applicable if there is no CRM feedback loop - say so as a finding.
- **T3 Pixel installed.** Firing on all pages, one pixel per ad account, no duplicate installs. Diagnostics "Confirm domains that belong to you" listing third-party domains means other sites feed the pixel and its website audiences - warn, fix with the domain allowlist.
- **T4 CAPI active.** Server-side events flowing alongside the pixel. Fail: no CAPI.
- **T5 Deduplication.** Pixel and CAPI events share an `event_id` so each conversion counts once. Fail: missing `event_id` or visible double-counting.
- **T6 Identity and match quality.** Click ID (`fbclid`) is populated on CRM records (check a contact, not the payload). Match quality per key event is judged by improvement over time, not an absolute number, because B2B contacts use work emails. Normalisation follows Meta's current developer docs - verify, do not assume.
- **T7 Domain verification and event prioritisation.** Domain verified in Business Manager. Event prioritisation (AEM) no longer exists in Meta, so it is not checked.
- **T8 Standard events.** Standard events, not custom ones, for anything Meta optimises on. Purchase for the main B2B conversion (signup, demo) is a pass when deliberate: Meta's purchase optimisation is its strongest model, built on e-commerce volume. Otherwise the closest standard event: demo request = Lead, signup = CompleteRegistration, trial = StartTrial. Ask whether a non-obvious mapping is deliberate before failing it.
- **T9 Attribution window.** 7-day click / 1-day view unless `meta.md` section 3 says otherwise, consistent across campaigns.
- **T10 Event freshness.** Events arrive without a long lag, and late-stage events are not older than Meta accepts.
- **T11 UTMs.** On all ad URLs, via a campaign-level URL template, so platform events can be joined to the CRM.

### 2. Structure and targeting
- **S1 Targeting fits the signal.** Broad (country and language, exclusions for customers, employees and job-seekers) is the default and the pass. Other structures are fine when each ad set has enough signal and a reason: broad plus a few suggestions, warm-only for a specific push, hard restrictions for legal or business needs. Fail only when the split starves an ad set of signal. Note: Meta removed detailed-targeting exclusions in Jan 2026 per Rebecca's notes - use Custom Audience exclusions; verify.
- **S2 Consolidated, with enough signal and budget.** Few campaigns and ad sets per segment. Each ad set gets at least 30 optimisation events a week, ideally around 50. Rebecca's rule of thumb for the budget: daily budget per ad set of at least 5 times the cost per result, which is about 35 events a week. Warm and cold not mixed without a breakdown.
- **S3 Learning status.** Share of ad sets in "Learning limited". Many in learning limited means the signal is too thin and consolidation or an earlier event is needed.
- **S4 Objective fit.** Each campaign's objective matches its awareness level and is judged by its own metric (Awareness: reach / ThruPlay, Traffic: landing page views, Leads: CPL and lead quality, Conversions: CPA and cost per qualified lead). Flag the traps: cheap clicks, CPL tunnel vision, reactions counted as demand, micro-conversions. Never compare campaigns that optimise for different signals.
- **S5 Bid strategy.** Does not throttle delivery (for example a bid cap below the recent cost per result). Lowest cost is the default unless there is a reason. Unknown without evidence.
- **S6 Placements.** Advantage+ placements on, or manual placements with a stated reason. Default focus is Feed, Reels and Stories.
- **S7 Customer exclusions.** Existing customers excluded from prospecting, with the customer list uploaded and refreshed (within 90 days).

### 3. Creative
- **C1 Creative diversity (concept x execution).** Two axes, both from the live ads. Concepts: distinct message territories (concept > iteration > version, see `${CLAUDE_PLUGIN_ROOT}/glossary.md`). Executions: distinct ways of making the ad, for example designed static, low-fi or native static, motion or micro-motion, product or UI demo, UGC or creator-fronted, founder, actor or non-actor talking head, long-form or VSL, carousel (full catalog: `${CLAUDE_PLUGIN_ROOT}/skills/build-write-creative/references/meta-creative-formats.md`). Meta's Andromeda delivery groups similar-looking ads and reaches different personas through different executions, so near-duplicates compete for the same people. Take the numbers from the script's concept, format and style tables. Pass: at least 3 concepts and at least 3 execution types, at least one person-fronted (creator, UGC, founder, employee). Warn: 3+ concepts but 1-2 execution types, or no person-fronted ads. Fail: one concept, or every ad is the same execution. Spend concentrating on 1-2 winners is normal under Andromeda and is not judged. Show spend, results and CPA per concept and per execution type. A concept that spent 2x the target cost per result or more with zero results is always a finding, whatever the status: replace the concept, do not iterate on it (no target in meta.md: use the account's own cost per result, and say so).
- **C2 Placement fit and specs.** Each ad has 4:5 media for feeds and 9:16 for Reels and Stories, 9:16 safe zones respected (key elements outside the top 14%, bottom 35% and 6% each side), video captioned with the hook in the first 2 seconds.
- **C3 Fatigue and freshness.** A tired ad: CTR down 20% or more (last 14 days of the window against the 14 before) with frequency over 3 means replace the creative (Rebecca's rule, the same numbers as analyse-creative). Use the script's fatigue table. The audit checks every live ad with 28 days of data; the creative read checks only ads off their cost target, so the audit can name more. A daily export gives only the average daily frequency, which reads low: say so. Also report the date of the last new concept.
- **C4 Hook and offer.** Hooks qualify the audience (role, workflow, situation), native over corporate, one idea per ad. The offer qualifies (educational vs action) and the landing page carries the ad's message. Judged from the ads and the landing page. If video data exists, show the 3-second view rate as a context line.
- **C5 Creative controls.** Related media, Advantage+ creative enhancements and Meta AI generated media are on only by choice. Each can be on by default and makes Meta deliver media the ad was not built with, so per-ad and per-concept reads stop meaning anything. Fail: on and not intentional. Ask before failing.

## Context lines (not scored)
Show CTR, CPC, CPM, frequency (prospecting and retargeting) and CPL as plain numbers for information, for example "CTR 0.9%, frequency 2.4, no target set". They never produce a status. The only use is C3.

## Output
Save to `clients/<company>/projects/audits/meta-audit-<YYYY-MM-DD>.md`. The reader is the client: what to do comes first, metadata last.
1. **Summary.** A 3-line verdict (the root cause in plain words, the key number against baseline), "Do now" (high impact plus quick, each under 30 minutes), "Next 30 days" (high impact, medium or hard), and the area summary: one line per group (tracking and signal, structure and targeting, creative) with a colour and the checks behind it. Red if any check fails, yellow if any warns, green if all judged checks pass. Unknown checks are shown grey and never count toward the colour; a group with only unknowns is grey. No single overall score, no pass / warn / fail totals. Every "Do now" item opens with the problem in plain words and its number, then the fix.
2. **Findings, grouped by section** (tracking and signal, structure and targeting, creative). Every check that is `warn` or `fail` becomes a finding, ordered within its section by impact, then ease. Tag each:
   - Impact: high, medium or low. Judge by effect on pipeline quality and signal.
   - Ease: quick (under 30 minutes), medium (a day or two), or hard (needs a rebuild or other teams).
   Mark high impact plus quick as "DO NOW". Each finding has: observation with evidence, diagnosis, recommendation. Keep the three separate. Explain any Meta mechanic in one plain sentence the first time (for example the signal floor). End each section with one "Passing:" line. The creative section opens with the per-concept and per-execution tables from C1.
3. All 23 checks, one line each: id, status, evidence.
4. Context lines.
5. **About this audit:** company, data window, what was provided, how many campaigns, ad sets and ads were reviewed, confidence, and what would settle each unknown.

Last step, before the user sees the audit: start the paid-os:checker agent on the saved file (give it the file path, this SKILL.md, the client folder, the exact script command you ran, and the Meta playbook rules: `${CLAUDE_PLUGIN_ROOT}/skills/build-campaign/references/meta-execution.md`, `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/meta-rules.md`, `${CLAUDE_PLUGIN_ROOT}/skills/build-write-creative/references/creative-rules.md` and `${CLAUDE_PLUGIN_ROOT}/glossary.md`), fix every "wrong" and "no evidence" it returns, then show the user the audit with the checker's list and what you fixed.

## Principles
1. This audits the state of the account. It does not judge how the account is run day to day.
2. Observation first, recommendation separately.
3. Unknown is not fail.
4. Platform claims are the platform's: write "Meta reports", not "proven".
5. Date everything. Say how much was reviewed. Low volume means low confidence - state it.
6. No fixed waits and no automatic stop rules. Recommend what to do now, with the count behind it and how sure you are. Never write "wait" or "judge over at least N weeks"; say what would change the call.
