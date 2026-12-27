---
name: close-campaign
description: Closes one paid campaign (Meta, Google Search or LinkedIn) - reads its results from the report script, writes results.md with target against actual and one lesson, and moves it to Closed on the campaigns board, so the next brief starts from it. A second agent checks it. Use when someone says "close the campaign", "close <campaign>", "how did the campaign end", or when a campaign reached its end date or was stopped.
---

# close-campaign

A campaign is not done when it stops spending. It is done when its result and its lesson are written where the next brief reads them.

## Read first
- `${CLAUDE_PLUGIN_ROOT}/glossary.md`, `clients/<company>/wiki/context.md` and the channel file, `wiki/<channel>.md`
- `clients/<company>/projects/campaigns/<campaign>/brief.md` (goal, target, stop and scale lines, dates), `plan.md`, `copy.md`
- `clients/<company>/projects/optimise/changelog.md`: what was changed while it ran
- the weekly reads in `projects/reports/` that fall inside its dates
- the Report settings lines and their exact names: `${CLAUDE_PLUGIN_ROOT}/skills/update-client-context/templates/report-settings.md`

No brief: close it on what the account and the change log show, and write "no brief" where a target would be.

Still delivering in the newest export: say so and ask whether it has ended. With no yes, write `results.md` marked "interim" and leave the brief and the board as they are. If nobody can answer, there is no yes.

## Numbers
Every number comes from the report script, never from the model. Run from the folder that holds `clients/`, with the campaign's real start date. A number the script does not print is missing.

### Meta
```
python -I ${CLAUDE_PLUGIN_ROOT}/skills/report-meta/scripts/meta_report.py clients/<company> custom --start <start> --end <end> --by campaign,adset,ad --campaign <campaign name>
```
One run gives the campaign, its ad sets and its ads for the whole window, then the campaign's CRM rows (leads, SQLs, cost per SQL, pipeline, matched on the UTM campaign), split by form and, when the CRM carries the ad name as an ad-level UTM, by ad.
- A cost per SQL marked * mixes events: quote the one event's number from the form split instead.
- The cost per result quoted against the brief's target comes from the ad set that optimises for the KPI, never from a line marked *.
- What worked is judged on the by-ad SQLs when the brief's KPI is a CRM number, with low volume said.
- The export holds three months: a campaign that started before that says INCOMPLETE, and you say so.

### Google Search
```
python -I ${CLAUDE_PLUGIN_ROOT}/skills/report-google/scripts/report_google.py clients/<company> custom --start <start> --end <day before the pull> --campaign <campaign name> --by adgroup --today <pull day>
```
End the window on the day before the pull, not on the campaign's end date: spend stops at the end date anyway, and SQLs count by the date they became SQL, so a window that ends with the campaign misses the SQLs that land after it.
- It gives tracking (which actions counted), the scorecard (spend, each lead action and its cost, visibility, CRM leads, SQLs, cost per SQL, pipeline), the CRM lane on the campaign's UTM, and the ad group table from the keyword export.
- The platform KPI is the lead action the brief names, from the scorecard, never Google's Conversions column. When tracking shows a non-lead action counted inside the dates, say so first.
- Google carries no utm_content, so the CRM splits by campaign only: what worked by ad group is judged on lead actions and their cost, with low volume said, never on SQLs.
- Why carries lost to rank against lost to budget over the whole campaign, and Quality Score under 7 and landing page experience by ad group.

### LinkedIn
```
python -I ${CLAUDE_PLUGIN_ROOT}/skills/report-linkedin/scripts/report_linkedin.py clients/<company> custom --start <start> --end <day before the pull> --campaign <campaign name> --by ad --today <pull day>
```
When the brief judges against another campaign, run that one over the same window and put both in the Table, side by side. Never add the two up.
- It gives tracking (LinkedIn's results against CRM leads), the scorecard, the CRM lane on the campaign's UTM (leads, share in ICP size, SQLs, cost per SQL, pipeline), the ad set table, LinkedIn against the CRM week by week, LinkedIn's results by ad and who you paid for.
- Each ad set is judged on its own objective: Website conversions on LinkedIn conversions, Lead generation on LinkedIn leads. Both are LinkedIn's counts ("LinkedIn reports 39"); the CRM decides leads and SQLs.
- The CRM is not split by ad: what worked by ad is judged on LinkedIn's results with low volume said, never on SQLs.
- Tracking first: under 20 leads on either side, LinkedIn against the CRM is counts and direction only, no percentage and no break date.
- Who you paid for goes in Why: the demographics shares (approximate, by campaign) against the CRM's leads in ICP size, under it and over it, never one "outside" number. When LinkedIn shows the right people and the CRM does not, say the cause sits after the click.
- This run has no fatigue or penetration table. Quote those lines from the weekly reads inside the campaign's dates, with their week. With none saved, run the script's `weekly` read with `--today <pull day>` and quote this campaign's lines. Never work them out yourself.

### Late SQLs
Close on the newest pull, whatever its age. Say the pull date and how many days have passed since the last lead. When that is less than the client's lead-to-SQL lag (about two weeks when it is not known), the SQLs and the result are "provisional": say what could still change and when a new pull would settle it.

## Write results.md
In the campaign's folder, in this order. One screen above Numbers.

1. **Result** - one line: the KPI, target against actual, hit or missed, and by how much.
2. **Table** - KPI, target, actual, source. One row for the platform KPI, one for cost per result, one per CRM number the brief named (SQLs, cost per SQL, pipeline). CRM numbers carry the script's under-count warning and the date of the CRM pull.
3. **Stop and scale lines** - each one in the brief: was it met, on what date, what was done (from the change log). A line judged over a shorter window than the campaign is read on those dates: quote a saved read that already ran that window, with its date, or run it. One that was met and not acted on is said plainly. They were recommendations, so say what was chosen, not that a rule was broken.
4. **What worked, what did not** - at most three lines each, by ad set, concept, style or format, each with its number and its count. Low volume is said next to the number.
5. **Why** - facts (script numbers), hypotheses (each with what would confirm it), missing. The same split as the weekly read.
6. **Lesson** - one sentence the next brief can act on, not a description of what happened. On small counts, say it is a direction.
7. **Next** - what the next campaign should keep, drop and test. A proposal for write-campaign-brief, not a decision.
8. **Numbers** - the script's output pasted unchanged.

## The second pair of eyes
Before the user sees the results, start the paid-os:checker agent on the saved `results.md`. Give it:
- the file path, this SKILL.md and the client folder
- the campaign's `brief.md`, the channel file, the change log and the weekly reads you used
- the exact command of every script run made here
- `${CLAUDE_PLUGIN_ROOT}/glossary.md`

Fix every "wrong" and "no evidence" it returns. A number a script printed is never edited.

## Then
- `brief.md`: `status: closed`.
- `projects/campaigns/campaigns.md`: the row moves to the Closed table with campaign, channel, KPI, target, actual, the lesson and the date.
- One line in the client's `log.md`.
- If the campaign was stopped in the account, a row goes into `projects/optimise/changelog.md` only when the user confirms it, with the date it was done.
- Show the user the results with the checker's list and what you fixed.

## The page
End with one line: "Want the results as a page for <reader>? (design-document)" Make or publish no page before a yes; if nobody can answer, there is no yes. The page leaves out section 8 Numbers.

## Rules
- Platform conversions are not pipeline. The verdict names both and never adds them.
- A missed target is written as missed. No softening, no blended number that hides it.
- If the CRM pull ends before the campaign's end date, the CRM rows are INCOMPLETE and the result says "provisional" until the next pull.
- Missing data stays blank.
- Nothing is changed in an ad account from here.

## Sources
- My own method.
- Ivan Falco, linkedin-ads (MIT with the Commons Clause): the LinkedIn fatigue read and the who-you-paid-for check, read through report-linkedin. His files and license are in `${CLAUDE_PLUGIN_ROOT}/skills/audit-linkedin/references/original-falco/`.
