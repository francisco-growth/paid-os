---
name: decide-weekly-changes
description: "Turns the latest weekly read (Meta, Google Search or LinkedIn) into this week's short list of account changes for one client, each as observation, impact, evidence, action, risk, confidence and rollback, as drafts a person approves and applies, and keeps the change log of what was actually changed. A second agent checks it. Use when someone says \"what do we change this week\", \"weekly decisions\", \"optimise <client>\", \"log this change\", or right after a weekly read."
---

# decide-weekly-changes

The weekly read says what happened. This says what we change, and what we leave alone. Lead: Nick Christensen's google-ads-agent-playbook (MIT): the Monday routine, the recommendation format, safety and change management, the change log. Written for Google ecommerce; used here for Meta B2B with the swaps below, and for Google Search B2B with the Google section. Their words and ours: `references/translation.md`.

## Read first
- `${CLAUDE_PLUGIN_ROOT}/glossary.md`, `clients/<company>/wiki/context.md` and the channel file `wiki/<channel>.md` for the channel in play
- the newest weekly read in `clients/<company>/projects/reports/`. Older than 8 days, or none: run the channel's report first (report-meta, report-google or report-linkedin).
- every running campaign's `brief.md` (kill and scale rules, check dates) and `plan.md`, from `projects/campaigns/`
- `clients/<company>/projects/optimise/changelog.md`: what changed in the last 4 weeks
- the last decisions file in `projects/optimise/`: what was proposed, what was done
- `references/original-nick/google-ads-agent-playbook/playbooks/monday-operating-system.md` and `playbooks/safety-and-change-management.md`
- the Report settings lines and their exact names: `${CLAUDE_PLUGIN_ROOT}/skills/update-client-context/templates/report-settings.md`
- for thresholds: `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/meta-decision-system.md` and `operating-check.md`
- Google: the Google section below and what it lists
- LinkedIn: the LinkedIn section below and what it lists

## Decide
Start from the read's calls (HOLD, FIX, TEST, INVESTIGATE) and its pacing section. For each line that moved, in this order:
1. **Is the data in doubt?** Tracking, a cross-file check that failed, an INCOMPLETE period. Then it is an investigation, never a performance change. It is also a stop: when the read carries a CHECK TRACKING line, or a kill or scale rule falls due on a count that is in doubt, stop there and ask the user, even in a run where quiet weeks are passed in one line. Bring the rule, why it cannot be read, and a proposed new check date: the first date on which the rule's window holds only clean days. On a yes, the new date goes into the decisions file and the brief's rule table. If nobody can answer, there is no yes: the rule stays as written and the question goes under Investigations.
2. **Did a kill or scale rule from a brief reach its threshold or its check date?** The rule's own action is the proposal.
3. **Is pacing off?** The read's pacing FIX is the proposal, with the daily budget from the script.
4. **Was this line changed recently?** (change log) Say the date and how many days and results there are since. An edit can restart learning, so lean to no second edit on the same line, and say how sure you are. A break the read shows (tracking, delivery stopped, spend far off) is acted on at once.
5. **Otherwise** Nick's decision rules: hold inside normal variance, fix what is broken before optimising, test only with a hypothesis, a metric and enough volume, scale only with enough signal, cut at the stop-loss.

The caps are Nick's: 0 to 3 account changes, 0 to 3 investigations, 0 to 2 new tests, per channel. More than that means it was not prioritised. "No change this week" is a valid result and is written down with its reason.

There are no fixed waits and no automatic stop rules. One bad week is acted on the day it shows: find the cause and recommend. A threshold is a recommendation: give the count behind it and how sure we are. Where a playbook says wait, still say what you see now and what would change the call.

## Google Search
Lead: Nick Christensen's google-ads-manager (MIT; read in place in `${CLAUDE_PLUGIN_ROOT}/skills/mine-search-terms/references/original-nick/google-ads-manager/`, not copied again): budget moves inside the current total, circuit breakers, propose then approve, "what's not changing and why". Fills: Corey Haines' bid change steps (`${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/google-search-playbook.md`, Bidding by conversion volume, Keywords and match types) and the latest mine-search-terms output. Same rules as report-google and audit-google: every line by campaign theme, lead actions only, the CRM is the judge, small counts said.

### Read first, Google
- `wiki/google.md`: structure, Report settings (lead_actions, min_conversions, targets)
- the newest `projects/reports/google-weekly-*.md`. Older than 8 days, or none: run report-google first.
- the newest `projects/optimise/search-terms-*.md` and its upload file, and whether the upload was applied (`changelog.md`)
- every running Google campaign's `brief.md` (rules, check dates) and `campaign.json` or `plan.md`

### Decide, Google
The five steps above hold. On Google they mean, in this order:
1. **Data in doubt.** The read's CHECK TRACKING (a non-lead action counted as a conversion), a SPLIT week (Google lead actions against CRM leads) or a failed cross-file check. Safety stop (Nick's circuit breaker): no budget, bid or bid strategy change on that theme until it is fixed, because smart bidding is learning from the wrong action. The fix itself is the change ("Pricing page view: primary to secondary") and needs an OK by name. A brief rule that reads lead actions still reads: lead actions are counted apart from the page view.
2. **Brief rules.** Kill and scale rules at their check date. When the rule's window expects fewer than min_conversions, the rule reads counts, not cost per lead (write-campaign-brief rule). The rule's action is the proposal.
3. **Visibility before money.** From the read's scorecard, per campaign: when rank is the bigger loss, the change is the page or the Quality Score part that is weak, never budget ("rank is the bigger loss (48%), fix the landing page before adding budget"). When budget is the bigger loss and cost per SQL on the 4-week CRM lane is at or under target (no target: under the period before, with its count), budget up is the proposal. Any confirmed loss to budget gets a change or a named reason in Left alone, however small: when cost per SQL is over target, the change is lower bids or narrower keywords, locations or hours, not more budget. When rank is the bigger loss but budget is lost too, fix the weak part and narrow keywords, locations or hours; no extra budget.
4. **Budget inside the total.** Move budget between Google campaigns inside the current Google total first (Nick). A rise of the total over 20% is said by name for approval. The daily budget comes from the read's pacing (Needed per day), never from chat maths.
5. **Bid strategy steps** (Corey), on lead actions in the last 30 days per campaign. Get the count from a script run, not the weekly read: `report_google.py clients/<company> custom --start <today minus 30> --end <yesterday> --campaign <name>`.
   - 0-15: Manual CPC or Maximize conversions, no target. A Manual CPC campaign stays manual; a Maximize conversions campaign stays as it is.
   - 15-30: the change is Manual CPC to Maximize conversions, still no target.
   - 30+ and steady (Corey's word: "stable"; say how many weeks it has held): add a target CPA at or a bit above the 30-day cost per lead action. Never below: a tight target stops delivery.
   - Move a target 10-15% a step (Corey; Nick's ceiling is 15-20%). Corey reads a step over two weeks and Nick over 7 days: give what the data since the step shows, with the count, and recommend. One change per campaign at a time: a bid strategy change and a budget change together cannot be read apart.
6. **Search terms.** An upload file not yet applied is one change ("import search-terms-<date>-upload.csv"). On a new or broad campaign, when the search terms read is older than a week: run mine-search-terms first and read it here. Its wrong-intent cost goes in the Observation.
7. **Match type.** Broad only when the campaign has 30+ lead actions a month, smart bidding on and a negative list (Corey). Otherwise broadening is not proposed, and any broad keyword already running is a warning in Left alone.

Never on Google: judge a week on Google's Conversions column (it mixes actions); add the themes up; let brand set the overall call; move budget on a cost per SQL from leads too young to have become SQLs without saying so and how many there are.

### Safety list, Google
Said by name before approval (Nick's list, in paid-os words): raising the total Google daily budget by more than 20%; changing a primary conversion action (including making one secondary); changing the bid strategy of the campaign with the most SQLs; broadening match types; account-level negatives or brand exclusions; pausing the campaign with the most SQLs; launching a new campaign.

### Write, Google
Same decisions file. With two channels, one block per channel (Meta, Google) under each heading. A Google change names campaign and ad group by their real names, the old and new value (EUR 90 a day to EUR 108), and in Evidence the read's table and row plus the search terms read when used. Section 5 Left alone says what is not changing and why, by theme, brand last.

## LinkedIn
Lead: Ivan Falco's weekly optimisation checklist and his kill and refresh rules (MIT + Commons Clause; read in place in `${CLAUDE_PLUGIN_ROOT}/skills/audit-linkedin/references/original-falco/linkedin-ads/knowledge-base/`: `bidding-strategy.md` Weekly Optimization Checklist and Bidding Approach, `creative-strategy.md` fatigue and refresh, `launch-checklist.md` post-launch, `scaling-strategy.md` penetration). Same rules as report-linkedin and audit-linkedin: every line by campaign and ad set on its own objective, the CRM is the judge, LinkedIn's counts are LinkedIn's, small counts said. Old and new LinkedIn names: `${CLAUDE_PLUGIN_ROOT}/skills/audit-linkedin/references/translation.md`.

### Read first, LinkedIn
- `wiki/linkedin.md`: audience tables, settings, section 5 (min_results_week, audience_sizes, lead_forms, targets)
- the newest `projects/reports/linkedin-weekly-*.md`. Older than 8 days, or none: run report-linkedin first.
- the newest `projects/audits/linkedin-audit-*.md`: its open fixes
- every running LinkedIn campaign's `brief.md` (rules, check dates) and `plan.md` (bidding phase dates, rotation dates, launch-day items)

### Decide, LinkedIn
The five steps above hold, in this order: tracking, then who you paid for, then ads, then budget. Diagnose before you touch: every change names the read's line that shows the cause, never a symptom alone.
1. **Data in doubt.** LEAD GAP on the whole file, a SPLIT week, the CRM INCOMPLETE, or a website conversion with no CRM leads behind it. Safety stop: no budget, bid or status change on that campaign on LinkedIn's count until it is fixed; read CRM leads instead. The fix (the form sync, the Insight Tag, the conversion's trigger page) is an investigation or a change by name. Small counts: under 20 leads on either side, LinkedIn against the CRM is counts and direction only, never a break date and never a rule's trigger on its own.
2. **Brief rules.** Kill and scale rules at their check date, read as the brief writes them (counts when a window expects under min_results_week). The rule's action is the proposal. Kill on LinkedIn's signals (CTR, leads or conversions as counts, cost per lead against the brief); scale only on CRM cost per SQL.
3. **Plan dates.** The plan's own switches fall due: bidding from automated to manual cost per click 20% below week 1's average (Falco, week 2), rotation from even to automatic (Falco, after 7-10 days). Each is one change, with the week-1 average cost per click from a script run (`report_linkedin.py clients/<company> custom --start <launch> --end <launch + 6> --campaign <name>`), never from chat maths. Small audiences (under about 10,000) and warm ad sets stay automated (Falco).
4. **Targeting (who you paid for).** The read's demographics section: titles, functions, seniority, company sizes or companies outside the audience table take impressions. The change is a draft exclusion list a person applies by hand (Falco: every week, non-negotiable; LinkedIn has no upload file). Name the facet, the value and its share of impressions as the read shows it. Demographics come by campaign: say which ad set it most likely comes from.
5. **Ads (fix an ad before you kill it).** The fatigue read, per ad set and per ad (the last 2 weeks 20%+ under the 4 weeks before them, each week on its own (2 bad weeks in a row) AND a change 20+ points worse than the rest of the account over the same weeks; if the rest of the account also fell 20%+ and the line is not clear of it = account-wide drop (season or market), not fatigue; otherwise one or both signals = watch; under 6 weeks of data = too young; per ad, under 30 clicks a week in the 4 weeks before the last 2, the drop and gap still print, marked "direction only, too few clicks to call": it can be named, never a FIX call on its own; frequency only as support). An account-wide drop is never an ad change: say it in Left alone with the rest of the account's change, an ad 3+ months old, fewer than 4 live ads, or CTR under 0.30% on a cold ad set (Falco post-launch: an ad or targeting problem; check targeting first). The change is new ads in the weakest ads' place (build-write-creative), never pausing the ad set. Recommend pausing an ad set when its brief's kill rule says so, or when new ads have not lifted it: give the days and results they have had and how sure you are.
6. **Budget last.** Only on an ad set whose demographics are clean and whose data is not in doubt. Penetration (Falco): 30-day under 25% or 60-day under 40% of the audience = raise budget; 35%+ healthy. Results a week under the bar: the fix in order is fewer ad sets, more budget on one, an objective with more volume. A move is 20% at most (Falco), inside the current LinkedIn total first; the daily budget comes from the read's pacing (Needed per day). Underspend on a small audience is a bid or audience question before it is a budget one (Falco: audience too small or bid too low).

Never on LinkedIn: judge a demo campaign on LinkedIn's cost per lead; add campaigns up; move budget on a cost per SQL from leads too young to have become SQLs without saying so; pause the ad set when an ad is the problem; read a trend from under 20 leads.

### Safety list, LinkedIn
Said by name before approval: raising the total LinkedIn daily budget by more than 20%; changing an ad set's objective or optimisation goal (it restarts learning; Falco: back to automated for a week); turning Audience Expansion or Audience Network on; changing the Lead Gen Form or its CRM sync; changing the website conversion or the Insight Tag; pausing the ad set with the most CRM SQLs; launching a new campaign.

### Write, LinkedIn
Same decisions file; with more than one channel, one block per channel under each heading. A LinkedIn change names campaign and ad set by their real names, the old and new value (EUR 105 a day to EUR 126; bid automated to manual EUR 5.40), and in Evidence the read's section and row. Section 5 Left alone says what is not changing and why, per campaign, in the order campaign, targeting, ads, budget.

## Write
`clients/<company>/projects/optimise/decisions-YYYY-MM-DD.md`:

1. **This week** - one line per item: the action and the line it touches, by its real name.
2. **Changes (drafts)** - each one in Nick's format, one short line per field:
   - Observation: what the read shows, with the number and the count.
   - Impact: what it costs or gains, in the client's terms (spend, cost per result, SQLs).
   - Evidence: the table and row in the read, the rule in the brief.
   - Action: the exact change: where, old value, new value.
   - Risk: what can go wrong, including a learning reset.
   - Confidence: high, medium or low, and why (volume, days of data).
   - Rollback: the value to restore and the signal that triggers it.
   - Approval: "needs an OK" on every change. The list below is said by name when it applies.
3. **Investigations** - the question, where to look, who can answer.
4. **Tests** - hypothesis, metric, minimum sample, what result would end it (`references/original-nick/google-ads-agent-playbook/templates/experiment-plan.md`).
5. **Left alone** - the lines that moved and get no change, with the reason in a few words.
6. **Last week's decisions** - each one: applied or not (from the change log), and what the read shows since.

Changes that always say so by name before approval (Nick's safety list, in Meta terms): raising total daily budget by more than 20%, changing an ad set's optimisation event, changing pixel, CAPI or attribution settings, launching a new campaign, pausing a campaign or ad set that holds most of the results, changing access or billing.

## The change log
`clients/<company>/projects/optimise/changelog.md`, newest first, one row per change the user confirms was made. Create it on first use:

```
| Date | Channel | Line | Change | Old | New | Reason | Data window | Expected | Review on | Rollback |
|---|---|---|---|---|---|---|---|---|---|---|
```

- A row is written only when the user says the change was made, with the date it was made. A proposal never goes in the log.
- Launches, pauses and budget changes from build-campaign and close-campaign go here too.
- "Review on" is the date the change becomes readable (usually a week after, or the brief's check date): a date to look, not a wait.

## Rules
- Drafts only. Nothing is changed in an ad account from here.
- Every number comes from the read (the script). A number that is not there is missing.
- One written reason for every decision, including the ones to do nothing.
- One day is a question, not a read. Never optimise on a cost per result marked * (shared spend) or low volume without saying so.
- When the brief judges on a CRM number, draw every line for an ad on that number or on what leads to it (share of leads at the ICP company size), never on cost per platform result alone.
- Cost per SQL by ad is readable only on leads old enough to have become SQLs (the client's lead-to-SQL lag; about two weeks when it is not known). On younger leads, read the ad's share of leads at the ICP company size and say that SQLs are still arriving.
- After the work: one line in the client's `log.md` with the file and the count of changes, investigations and tests.

## The second pair of eyes
Before the user sees the decisions, start the paid-os:checker agent on the saved file. Give it:
- the file path, this SKILL.md and the client folder
- the weekly read the decisions come from, and the exact command of any script run made here
- the rules: `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/operating-check.md`, the channel's playbook files named above and `${CLAUDE_PLUGIN_ROOT}/glossary.md`. This SKILL.md comes first where they differ (no fixed waits, no automatic stop rules).

Fix every "wrong" and "no evidence" it returns, then show the user the decisions with the checker's list and what you fixed. A number a script printed is never edited.

## Sources
- Nick Christensen, [google-ads-agent-playbook](https://github.com/nickyc1/google-ads-agent-playbook) (MIT): the routine, the format, safety and the change log. His files and license are in `references/original-nick/google-ads-agent-playbook/`. His [google-ads-manager](https://github.com/nickyc1/google-ads-manager) (MIT): the Google rules, read in mine-search-terms.
- Corey Haines, [marketingskills](https://github.com/coreyhaines31/marketingskills) (MIT): bid steps, match types and the check order, read in advise-ads.
- Ivan Falco, linkedin-ads (MIT with the Commons Clause): the LinkedIn routine, read in audit-linkedin.
- Learned from: Canberk Beker's free LinkedIn Ads course (https://www.adconversion.com/course/linkedin-ads-103). Nothing from it is reproduced here.
