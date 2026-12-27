---
name: analyse-creative
description: "The creative read for a B2B SaaS client on Meta or LinkedIn: which concepts and ads work, which ad is tired, which concept to replace, against the target cost per conversion. A script computes every number, colour, winner and flag; Claude writes a short read on top and a second agent checks it. Use when someone says \"creative analysis\", \"creative read\", \"which creative won\", \"which concept works\" or \"is any ad tired\". Not the brief for the next ads: that is brief-creative."
---

# analyse-creative

The read judges each ad on its campaign's one conversion against the target, once the ad has spent twice that target. It diagnoses in hook-funnel order, checks fatigue only on ads that look bad, and flags a concept that takes over half the spend or gets nothing. The read flags; the brief decides what to make next.

## Before starting
1. Find the client: `clients/<company>/`. The channel is Meta or LinkedIn: the one the user names, or the one that has an ad export.
2. Needs: `concept` in `ad_naming`, the ad export by day, and one conversion per campaign. The settings lines are in `${CLAUDE_PLUGIN_ROOT}/skills/update-client-context/templates/report-settings.md`.
   - **Meta:** `wiki/meta.md`, section 5, and `meta-ad*.csv` in `raw/performance/meta/`. Target in `kpi_targets`.
   - **LinkedIn:** `wiki/linkedin.md`, section 5, and `linkedin-ad-performance-daily*.csv` in `raw/performance/linkedin/`. Target in `target_cpl`. A Lead generation campaign is judged on LinkedIn's Leads, a Website conversions campaign on its Conversions.
3. No target: the script uses the campaign's average over the last 4 weeks and says so.
4. No export: give the export instructions below and stop.
5. Another channel: say it is not built. Never compute a creative read by hand.

## Run
From the folder that holds `clients/`:

```
python -I ${CLAUDE_PLUGIN_ROOT}/skills/analyse-creative/scripts/analyse_creative.py clients/<company> [--channel meta|linkedin] [--start YYYY-MM-DD --end YYYY-MM-DD] [--campaign <exact name>]
```

- Weekly: no dates (the 28 days to the last day of data). Monthly: `--start` and `--end` on the month's first and last day. In a 7-day window most ads stay grey and a concept at zero can stay under twice the target, so do not read one week alone.
- Only days before today are read. An export that runs past today (made-up data) is read to its last day, and the script says so. `--today YYYY-MM-DD` sets another reference day.
- A question the read does not cover: say so. Never compute the answer in chat.

## Write the read
Save to `projects/reports/<channel>-creative-<end date>.md` (meta or linkedin), in this order:
1. **TL;DR** - 4 lines at most: the winning concept and each flag, plus one question only if the answer would change a flag.
2. The script's output from "## Creative read" down, unchanged, with one line of plain takeaway above each table.

## The second pair of eyes
Before the user sees the read, start the paid-os:checker agent on the saved file. Give it:
- the file path, this SKILL.md and the client folder
- the exact command you ran, without `--dashboard` (that option writes files)
- the files by path: context.md, the channel file, the ad export, and the Creative Tracker if there is one
- the rules: `${CLAUDE_PLUGIN_ROOT}/glossary.md`
- five things to look for on top of its own list:
  - the script's output changed, cut or reordered
  - a TL;DR or takeaway line that the script's numbers do not show
  - a count that lost its "low volume" mark
  - a flag, colour or winner the script did not print
  - advice on a tired ad that differs from its flag (pause, no new version, refresh)

Don't tell it which lines you doubt. Fix every "wrong" and "no evidence" it returns. A number the script printed is never edited: show the user what the checker says about it.

## Stop
- One line in the client's `log.md`: date, file, winner and flags.
- Give the TL;DR and the checker's list with what you fixed.
- **Asked for a creative analysis:** go on to brief-creative, which stops for approval.
- **Asked for a creative read or one question:** offer the brief in one line and stop.
- Then offer the report page in one line. Make or publish no page before a yes; if nobody can answer, there is no yes.

## Creative report page
Only on a yes. A report, not a dashboard to explore: one window per run, no date picker. Built as a Claude dashboard (artifact type "Data", named "<Client> creative report"), two tabs: media buyer (total cost per conversion with its gap to target in words, such as "25% above target", left out when the client has no target; winner and flags as a table - what, do next, why - then a concept table, an ad table, weekly share of spend and weekly cost per conversion by concept) and creative team (ad cards by concept with asset links from the Creative Tracker).
1. Add `--dashboard clients/<company>/projects/reports/creative-dashboard-<end date>` to the same run. It writes four JSON files (`creative-summary`, `-result`, `-table`, `-weekly`), each `{rows, meta}` with the script's own text, so every number on the page comes from the script.
2. First time for a client: create the dashboard from the Data type. After that: upload the four files to the client's existing dashboard and point its datasets at the new files. The page does no maths. It says what is good or bad by the script's rules; why it happened goes in the written read. Never point a dataset at a live platform query: viewers outside the owner's organisation see no live data.
3. The dashboard link goes in the client's `log.md` line.

## Export instructions
Leave the file as downloaded, with the window in the name. From the 1st of the month 3 months back to yesterday, so fatigue has enough weeks.
- **Meta Ads Manager:** level Ads, breakdown By time > Day, CSV, summary row off, saved as `meta-ad-daily_<start>_<end>.csv`. Columns: Campaign name, Ad set name, Ad name, Amount spent, Impressions, Link clicks, Landing page views, Frequency, 3-second video plays, ThruPlays, and one column per conversion named in `kpis`. Without Frequency there is no fatigue check; without the video columns hook and hold rate stay blank.
- **LinkedIn Campaign Manager:** ad level, time breakdown Daily, saved as `linkedin-ad-performance-daily_<start>_<end>.csv`. Columns: Campaign Name, Ad Set Name, Ad Set Objective, Ad Name, Spent, Impressions, Clicks, Leads, Conversions.

## Rules
- The script decides colours, winner, diagnosis and flags. Never recolour, re-rank or add a flag.
- A number that is not in the script output is missing.
- A count marked low volume is direction only: quote the count next to the cost.
- LinkedIn has no daily frequency per ad and no video plays: those columns stay blank. Its fatigue rule is click-through: the last 2 weeks, each 20% or more under the 4 weeks before them, with 6 weeks of data to judge.
- Platform conversions are not pipeline. CRM quality by concept is not in this read.
- Nothing is changed in the account from a read.

## Adding a channel
One function `load_<channel>` in the script returns the shape described at the top of the script, plus an entry in `CHANNELS`. A channel whose fatigue rule differs gets its own fatigue check; the colour, winner and concept flags stay as they are.

## Sources
- Francisco's own method: the colours, the winner, the concept flags, the diagnosis order and the script.
- Rebecca Rae Barton, claude-marketing (MIT): the Meta fatigue numbers (click-through down 20% with frequency over 3).
- Ivan Falco, ads-skills (MIT + Commons Clause): the LinkedIn fatigue rule builds on his "falling click-through over 2+ weeks". His license is in `${CLAUDE_PLUGIN_ROOT}/skills/audit-linkedin/references/original-falco/`.
- Corey Haines, marketingskills (MIT), adapted by him in part from Ivan Falco: no new version for a worn-out tired ad. His license is in `${CLAUDE_PLUGIN_ROOT}/skills/brief-creative/references/original-corey/`.
