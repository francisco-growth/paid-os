---
name: write-growth-plan
description: "90-day Meta growth plan for a B2B SaaS client, written as the core of a proposal: goal, one block per month, deliverables, media budget, asks and next step, from the client's context, the newest Meta audit and the newest weekly read. No fee in it. Use when someone says \"90-day plan\", \"growth plan for <client>\", \"write the proposal plan\", after audit-meta, before a proposal or the first month with a client."
---

# write-growth-plan

The plan a client reads before they say yes. It says where the money goes for 90 days and how we both know it worked.

## Read first
- `${CLAUDE_PLUGIN_ROOT}/glossary.md`
- `references/proposal-structure.md`: the sections, their order, and what stays out
- `clients/<company>/wiki/context.md` and `wiki/meta.md`: business, buyer, targets, budget
- the newest `projects/audits/meta-audit-*.md`: its findings become the priorities
- the newest weekly read, `projects/reports/meta-weekly-*.md`: recent movement, for "Where you are today"
- the newest strategy one-pager, `projects/strategy/strategy-one-pager-*.md`, if it exists: the plan never contradicts it
- notes from calls with the client, if they exist

**No audit?** Offer audit-meta first. If the user wants the plan now, write it from what exists and say so at the top.

## Write
- **Reader.** The CEO. Business results first: pipeline, customers, what each one costs. Account mechanics go inside a priority, in plain words. No hype.
- **Goal.** Two views, never one number alone:
  - Business: SQLs and qualified pipeline from Meta, counted in the CRM. Read them next to demand from all sources, because attribution moves leads between sources.
  - In the platform: conversions a week, cost per conversion, and whether both improve.
  - Targets come from `wiki/meta.md` or `context.md`. If there are none, they are agreed with the client in the first two weeks.
- **The 90 days.** One block per month: an objective, and as many priorities as the audit supports. No week-by-week. Say that results can change the priorities.
  - Month 1 always holds discovery. With a live account, it also stops the waste and builds the first ads. Without one, it is discovery, setup and the ads for launch.
  - Month 2 tests, and finds what brings qualified leads.
  - Problems are fixed the day they show, in any month. The months never delay a fix. No line waits a set number of days before we read or act, even when the one-pager has one: keep its threshold, drop its wait, and tell the user in chat.
  - Month 3 puts more money behind what works, cuts what does not, and ends with the 90-day review.
- **Missing input.** Write `[fill: what is needed]`, never an invented line. The proof point, the client's first name and the agreed targets are often missing.
- **Numbers.** Every number comes from a file you read, with its period next to it: "EUR 93 per demo request, last 4 weeks". Two periods never share a sentence without their dates.
- **When files disagree**, the plan shows one value, from the newest file, or a `[fill]` if only the client can settle it. The disagreement goes to the user in chat. The client never reads about our files, or an ad's internal number.
- **One client's numbers stay with that client.** For a sample or a portfolio piece, replace every name and number, and say "made-up data" in the first line.

## Output
`clients/<company>/projects/strategy/growth-plan-90d-YYYY-MM-DD.md`. Short bullets, no section longer than it needs.

Before the user sees the plan: start the paid-os:checker agent on the saved file. This skill has no script, so there is no command to give. Give it:
- the file path, this SKILL.md and the client folder
- the files that hold the numbers, by path: `wiki/context.md`, `wiki/meta.md`, the exact audit, weekly read, one-pager and creative read or brief you used, every other client file you opened, and the raw exports behind them (`raw/performance/meta/`, `raw/crm/`, `raw/budget/`)
- the playbook rules: `references/proposal-structure.md` in this skill's folder, `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/meta-rules.md` and `${CLAUDE_PLUGIN_ROOT}/glossary.md`
- four things to look for on top of its own list: a line that makes us wait a set number of days before we read or act, a number with the wrong dates, a number that is in none of those files, and a line that tells the client our files disagree. Don't tell it which lines you doubt.

Fix every "wrong" and "no evidence" it returns. When no file settles a number, take it out or write `[fill: what is needed]`. Then:
1. Show the user the summary, every `[fill]` line, any number that files disagree on, and the checker's list with what you fixed.
2. Add one line to the client's `log.md`.
3. Offer the page in one line: "Want it as a page for the client? (design-document)". Make or publish no page before a yes; if nobody can answer, there is no yes.

Sending it is the user's step.

## Sources
- Francisco's own pages and client work: the goal table with two views, one block per month, the order of the sections.
