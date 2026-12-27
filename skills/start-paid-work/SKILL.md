---
name: start-paid-work
description: Front door for paid ads work. Use first whenever someone names a paid stage or job in plain words - "I'm doing reporting", "audit this account", "context for X", "plan the next campaign", "build the campaign", "creative analysis for <client>", "what do we change this week", "work on <client>" - or asks which paid tool to use. Matches the job to a stage in the paid-os README, loads the client's files and the last outputs, then runs the stage's tool.
---

# start-paid-work

paid-os holds the method. The client folder holds the data. This skill connects the two before any paid work starts.

Private folder: `${user_config.private_folder}`

- If that line shows a real folder that holds `<private folder>/playbooks/paid-strategy-one-pager.md`, that is the strategy one-pager: open it first and leave the built-in `${CLAUDE_PLUGIN_ROOT}/playbooks/paid-strategy-one-pager.md` closed.
- If there is no such file, or the line is empty or still shows a `${...}` placeholder, use the built-in one and don't mention it.
- Never write the private folder's path or file names in a client's files.

## Steps
1. **Stage.** Read `${CLAUDE_PLUGIN_ROOT}/README.md`. Match what the user said to one stage (context, audit, strategy, build, report, optimise) and one channel (Meta, Google Search or LinkedIn; ask in one line when it is unclear). If two stages fit, ask which in one line.
   - "Creative analysis" is not one stage: it is analyse-creative then brief-creative, run end to end without stopping between them. Meta and LinkedIn.
2. **Client.** Find `clients/<company>/` in the folder that is open, or one level down. If no company was named and there is more than one, ask which. If the folder does not exist, the job is update-client-context.
3. **Load, in this order:**
   - `${CLAUDE_PLUGIN_ROOT}/glossary.md`
   - on Strategy: the one-pager page (the private one when there is one, see above)
   - the client's `wiki/context.md`, the `wiki/<channel>.md` for the channel in play, and `wiki/brand/` if it exists
   - the top 5 lines of the client's `log.md`
   - the newest file or two in the stage's folder under `projects/` (see Client folder in the README)
   - for the channel in play, its newest weekly read: `projects/reports/google-weekly-*`, `meta-weekly-*` or `linkedin-weekly-*`. On Google Optimise also the newest `projects/optimise/search-terms-*.md` and whether its upload is in `projects/optimise/changelog.md`. On LinkedIn also the newest `projects/audits/linkedin-audit-*.md` (its open Do now items)
   - on creative analysis: the newest `projects/reports/*-creative-*.md` and the newest `projects/campaigns/*/creative-brief-*.md`
4. **Say where things stand** in three lines at most: the stage, the tool you will use and why, the last output for that stage with its date. Write these lines as a message before you run the tool. Then run it (on creative analysis both, in order, with a fresh read even when an old one exists).
5. **The one-pager, when it is the job.** It is a page, not a skill, so this skill fills it. Save it as `clients/<company>/projects/strategy/strategy-one-pager-<year>-q<n>.md` with either page: the later tools look for that name. Then start the paid-os:checker agent on the saved file, with this SKILL.md, the page you filled and the client folder, and fix what it marks wrong or no evidence before the user sees it.

## Rules
- A missing file is an "if", never a stop: no `wiki/brand/` means the audience comes from `wiki/context.md` and you say so once. No last output means "first run".
- No fixed waits and no automatic stop rules. A page or file that has a check date or a stop line: keep the threshold as a recommendation, with the count and how sure we are, and read it daily from day 2. A page you fill has no check date and no "wait until" line.
- Read only in ad tools. Nothing is changed in an ad account from here.
- Missing data stays blank. Never an invented number.
- After the work, one line in the client's `log.md`, newest first: date, what was done, the file. Account changes do not go there; they go in `projects/optimise/changelog.md`.
