---
name: write-campaign-brief
description: Writes the brief for the next paid campaign of one B2B SaaS client - one campaign on one channel, before any ad copy - checks it, then stops for approval. Use when someone says "plan the next campaign", "write the brief", "campaign brief for <client>", "what do we run next", or before build-campaign when no approved brief exists.
---

# write-campaign-brief

The brief is what gets agreed before money is spent. Ad copy comes later, in build-campaign. Nothing is built without an approved brief.

## Your own versions
Private folder: `${user_config.private_folder}`

- If that line shows a real folder, look there first for each file this skill opens from its own `references/`: same path, `<private folder>/skills/write-campaign-brief/references/<file name>`. If the file is there, use it instead of the built-in one.
- If the line is empty or still shows a `${...}` placeholder, there is no private folder. Use the built-in files and don't mention it.
- A private template keeps its own headings and its own check. Still fill every channel table from the channel's reference file, in the section where it fits.
- In the brief's Sources, say only "built-in" or "own version" for the template and the check. Never write the private folder's path or file names in a client's files.

## Read first
- `${CLAUDE_PLUGIN_ROOT}/glossary.md`
- `clients/<company>/wiki/context.md` and the channel file, `wiki/<channel>.md`
- `clients/<company>/wiki/brand/`, if it exists
- the newest files in `projects/strategy/` (one-pager, growth plan), `projects/reports/` and `projects/audits/`, if they exist
- `projects/campaigns/campaigns.md` and the `results.md` of the last closed campaign, if they exist
- `${CLAUDE_PLUGIN_ROOT}/playbooks/signals.md`: which event to bid on, and what to do at low volume (Google and Meta)
- `references/brief-template.md` and `references/brief-check.md`
- the rules for the channel: `references/meta.md`, `references/google.md` or `references/linkedin.md`

## If something is missing
- **No strategy**: write from context.md and say so in Sources.
- **No brand files**: audience and message come from context.md and `raw/voc/`, marked (inferred). Say once that build-brand-brain would fix it.
- **No past campaign**: use the account history from the newest read. No history at all: write "no past data" and the reasoning behind the target.
- **No board**: create `projects/campaigns/campaigns.md` with one table: Campaign, Channel, Stage, KPI, Target, Actual, Dates, Launch check, Next. Add a second table, Closed: Campaign, Channel, KPI, Target, Actual, Lesson, Closed.

## Steps
1. **Pick the campaign.** One campaign, one channel, one goal. Propose it in three lines: what it is, why this one next, and what it replaces or runs next to. If two are close, name both and recommend one.
2. **Name it** with the naming rule in the channel file. The folder is `projects/campaigns/<campaign name>/`.
3. **Write `brief.md`** from the template, with the channel's rules.
4. **Run the check** in `brief-check.md`. Fix every "no", or say what only the user can answer.
5. **Add the board row**, stage `brief`.
6. **Stop.** Show the snapshot, the check and every line marked (inferred). On a yes: `status: approved`, the person's name in `approved_by`, the date in `approved_on`, board stage `approved`. Only a named person approves, never Claude.
7. **Offer the page** in one line: "Want the brief as a page for the client? (design-document)". Make or publish no page before a yes; if nobody can answer, there is no yes.

## Rules
- Short: one line per field, reasoning in Sources.
- Every number has a source. A number with no source stays blank.
- Never invent a metric, a customer or a quote.
- Read exports with a script, never with a text search: LinkedIn's can be UTF-16, which a text search reads as empty. Say something is missing from an export only after a script looked.
- The platform learns from one event, people steer by a leading KPI, and the business result decides. The brief names all three.
- Never scale on platform numbers alone.
- Stop and scale lines are recommendations a person approves, read daily from day 2. They never make us wait: no rule is held for a later check date. A stop line looks at the last 7 days, or at spend so far on one ad, and we act the day it is met. In the first 7 days, compare with what the spend so far should have brought, not with a full week. A scale line always needs SQLs in the CRM. After a budget step, keep reading daily and take it back if cost per SQL jumps, with no set number of days to wait, even when an older client file has one. Only the business result has a fixed date, because SQLs come late.
- A stop or scale line uses a cost per result only when its window should bring at least `min_conversions` results (channel file). Below that it uses a count: "fewer than 2 demo requests in the last 7 days".
- The daily budget times the campaign's days fits the month's sheet in `raw/budget/`. A new campaign says what it takes money from.
- One line in the client's `log.md` at the end.

## Sources
- Francisco's own pages: campaign plan, campaign-level measurement, strategy, Google strategy.
- Corey Haines, marketingskills (MIT): Google intent ladder, structure and bidding by volume.
- Ivan Falco, ads-skills (MIT + Commons Clause): LinkedIn audience, budget, bidding and launch rules.
- LinkedIn's own help pages: objectives, goals and audience sizes, listed in `references/linkedin-execution.md`.
- Learned from: Canberk Beker's free LinkedIn Ads course (https://www.adconversion.com/course/linkedin-ads-103). Nothing from it is reproduced here.
