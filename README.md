# paid-os: paid ads for B2B SaaS

A free Claude Code plugin for running Meta, LinkedIn and Google Ads (Search only). It has 23 skills, one per job, from the first account audit to the weekly changes.

It does the slow part, such as reading exports, comparing weeks and writing briefs, so you can spend your time on decisions.

## Who it is for
- Marketers who run paid ads for a B2B SaaS company
- Freelancers and agencies with several B2B SaaS clients

You need to know paid ads. It prepares the work, and you make the decisions.

## The six stages

| Stage | What it answers | Skills |
|---|---|---|
| 1. Context | Who do we sell to, and is tracking right? | update-client-context, build-brand-brain, set-up-tracking |
| 2. Audit | What is broken or wasted? | audit-meta, audit-google, audit-linkedin, mine-search-terms, scan-competitor-ads |
| 3. Strategy | What do we do next, and why? | write-growth-plan, write-campaign-brief |
| 4. Build | What do we launch? | brief-creative, build-write-creative, build-campaign, build-optimise-landing-page |
| 5. Report | What happened, and why? | report-meta, report-google, report-linkedin, analyse-creative, design-document |
| 6. Optimise | What do we change this week? | decide-weekly-changes, close-campaign |

advise-ads works across the stages, for strategy, targeting, bidding and budget questions.

Not sure which one you need? Describe the job in your own words, and start-paid-work picks the skill.

## How it works
- **Scripts do the math.** In audits and reports, the main numbers come from a script, not from the AI.
- **A second agent checks.** It reads audits, reports and campaign builds against your files before you see them.
- **Your CRM counts too.** If you add a CRM export, most reports show leads and SQLs (sales qualified leads) next to the platform's numbers.
- **You approve.** It writes drafts and upload files, and does not change your ad accounts. Check the preview before you import.

## Example: progressive value signals
Few people finish your demo form, so Google and Meta have little to learn from. The signals playbook shows how to give each step a value, from your deal sizes and win rates:

| Furthest step reached | Become customers | Value, small company | Value, large company |
|---|---|---|---|
| Email left (size unknown) | 2% | EUR 120 | EUR 120 |
| Qualifying questions answered | 4% | EUR 120 | EUR 600 |
| Demo booked | 10% | EUR 300 | EUR 1,500 |

Now you can see which campaigns bring people who get further and fit better, even when they don't book. Start by tracking the value without bidding on it, and keep judging results on booked demos.

The numbers are invented. The full method, with its sources, is in the [signals playbook](playbooks/signals.md).

## Install
You need [Claude Code](https://code.claude.com/docs), Git and Python 3. Run this in your terminal:

```bash
claude plugin install paid-os --marketplace francisco-growth/paid-os
```

Then start a new Claude Code session. The option to add your own templates can stay empty.

## First run
1. Open Claude Code in the folder where you keep client work.
2. Type "Set up the context for" and the company's name. It asks about the business, the targets and the ad accounts.
3. Name the job, for example "Audit the Google account for Acme". It tells you which files it needs and where to save them.

The scripts read files: exports from the ad platforms and the CRM, or API data saved with the same columns.

## License
[MIT](LICENSE) for my own parts: use them, change them, sell them, as long as the copyright notice stays.

One exception: the parts built on Ivan Falco's work can't be sold. The list is in [License details](#license-details).

## Credits
Built on the open work of Corey Haines, Nick Christensen, Ivan Falco, Rebecca Rae Barton and others. [Sources](#sources) shows who is behind each part.

## About me
I'm Francisco. 9 years in paid ads, $30M+ managed, and 30+ companies across Europe, the US, Australia and the Middle East. Today I focus on B2B SaaS, and I built paid-os for my own work.

## Questions
Stuck on something, or want help with your ads? Message me on [LinkedIn](https://www.linkedin.com/in/franciscosamarques/).

Found a mistake? [Open an issue](https://github.com/francisco-growth/paid-os/issues).

## Every tool in detail

### Context
Who we sell to, the accounts, the targets, the tracking.

| Tool | Use when | You get |
|---|---|---|
| update-client-context | You start with a company, or something about it changed | `wiki/context.md` (business, buyer, goals, stages, offers) plus one file per channel, `wiki/meta.md`, `wiki/google.md`, `wiki/linkedin.md` |
| build-brand-brain | The client has no brand files, or copy reads generic | `wiki/brand/`: who buys, what we say, how we sound, words to use |
| set-up-tracking | Tracking has to be set up, or conversions are missing, doubled or not trusted | A tracking plan or a diagnosis per platform, done only when a test conversion arrives |
| Signals playbook (`playbooks/signals.md`, rules to look up) | You choose which event the ads bid on and what each event is worth | The rule with its source |

### Audit
What is broken or wasted in an account.

| Tool | Use when | You get |
|---|---|---|
| audit-meta | First week on a Meta account, or a quarterly check | 23 checks on tracking, structure and creative |
| audit-google | First week on a Google Search account, an audit from exports, or a check before you scale | 24 checks on tracking, budget by theme, visibility, keywords and search terms, locations and landing pages, with cost per SQL from the CRM |
| audit-linkedin | The same, on LinkedIn | 21 checks on tracking, structure and budget, who you paid for, and the ads |
| mine-search-terms | You want to know what the Google searches buy | New negatives and new keywords, with an upload file for Google Ads Editor |
| scan-competitor-ads | You plan a campaign or need ideas | What competitors say, offer and show, and the gaps nobody uses |

- Every check ends as pass, warn, fail or unknown. No evidence means unknown, never a guess.
- The audits judge against the client's own targets, the CRM and rules with a named source. Industry averages are context only.
- They judge the account as it is now. A problem that is already fixed is told, not failed.
- A second agent, the checker (`agents/checker.md`), reads each finished audit, 90-day plan, report, creative read, creative brief, set of ads, campaign build, campaign result, landing page and design-document page against the files, and re-runs the script where there is one. You see the work after its corrections.

### Strategy
What to do and why. The approved brief is the handover to Build.

| Tool | Use when | You get |
|---|---|---|
| Paid strategy one-pager (`playbooks/paid-strategy-one-pager.md`, a page to fill in) | You set the direction for a quarter, before any brief | One page: goals, audience, offer, creative, measurement with when we act, budget by channel, campaigns to keep, change, launch or stop. Each "launch" row gets its own brief |
| write-growth-plan | A prospect or a new client needs a 90-day plan for Meta | The plan at the core of a proposal: goal, one block per month, what they get, media budget. No fee in it. The checker reads it before you do |
| write-campaign-brief | You plan the next campaign | `brief.md` in the campaign's folder, checked, then waiting for your approval |

### Build
From the approved brief to a campaign ready to load. A person launches.

| Tool | Use when | You get |
|---|---|---|
| brief-creative | A creative read is done and you need the next batch of ads, on Meta or LinkedIn | `creative-brief-<date>.md` in the campaign's folder: which concepts to grow or replace, how many ads of what, sizes and direction. The checker reads it before you do, then it waits for your approval |
| build-write-creative | A creative brief is approved, a running ad needs new versions, or you need a few ads, headlines, hooks or scripts | `creative-copy-<date>.md`: each ad in full, the line in the client's files that backs each claim, and what is still to confirm. For Meta, also an upload file. The checker reads it before you do, then it waits for your approval |
| build-campaign | A brief is approved | `plan.md`, `copy.md` with every ad in full, `launch-check.md`, and the file to load: a bulk upload file (Meta), a Google Ads Editor import file (Google Search) or a setup checklist (LinkedIn). The checker reads it before you do |
| build-optimise-landing-page | A campaign needs its landing page, or a page does not convert well enough | A wireframe with the copy for your approval, then one HTML page with a launch check; or a review with fixes sorted into fix now, test or investigate. The checker reads it before you do. Nothing is published without your yes |
| Conversation ads page (`playbooks/conversation-ads.md`, a page to read) | You write LinkedIn conversation or message ads | Specs, copy and button rules, the sender and how to measure. Ivan Falco's page with 4 edits, listed at the top. His license, MIT + Commons Clause, sits next to it |

- brief-creative starts from a creative read, which analyse-creative makes.
- build-write-creative writes ads for a campaign that exists. For a new campaign, build-campaign writes them.
- A claim that only an old ad makes stays out of the new ads, and no ad names another company or app.
- build-campaign reads the creative brief when the campaign brief names it.
- The stop and scale lines are read every day from day 2, and money is added only on SQLs in the CRM.
- For Google and LinkedIn a script checks lengths, links, settings and budget. Meta has no script yet.
- Check the preview before you import the Meta or Google file.

### Report
What happened, and what it says to do next.

| Tool | Use when | You get |
|---|---|---|
| report-meta | You want the week or the month on Meta, or a performance question | What moved and why, one call per line (hold, fix, test or investigate), budget pacing against your budget sheet and the CRM next to Meta. A script computes every number. The checker reads it before you do |
| report-linkedin | You want the week or the month on LinkedIn, or a performance question | What moved and why by campaign, each on its own objective, one call per line, who you paid for, penetration, pacing and the CRM as the judge. A script computes every number. The checker reads it before you do |
| report-google | You want the week or the month on Google Search, or a performance question | What moved and why by campaign theme, brand apart, one call per line, budget against rank, pacing and the CRM as the judge. A script computes every number. The checker reads it before you do |
| analyse-creative | You want to know which ads and concepts work, on Meta or LinkedIn | A creative read against your target: the winning concept, tired ads, concepts to replace and a colour per ad. A script computes every number. The checker reads it before you do. A dashboard page only on your yes |
| design-document | A read, audit, plan or brief has to go to someone else | One HTML page they can read alone: verdict on top, each section in the shape its content needs, in a neutral look. The checker reads it before you do. Nothing is published without your yes |

### Optimise
What to change this week, and what each finished campaign taught us.

| Tool | Use when | You get |
|---|---|---|
| decide-weekly-changes | Right after the weekly read, Meta, Google Search or LinkedIn: what do we change this week (on LinkedIn: who you paid for, ads, then budget) | At most 3 changes, 3 investigations and 2 tests, each as observation, impact, evidence, action, risk, confidence, rollback. Drafts for you to apply. The checker reads it before you do |
| decide-weekly-changes | You made a change in the account | One row in `projects/optimise/changelog.md` |
| close-campaign | A Meta, Google Search or LinkedIn campaign ended or was stopped | `results.md` in the campaign's folder: target against actual, what worked, one lesson. The board moves it to Closed and the next brief reads it. The checker reads it before you do |

### Every stage

| Tool | Use when | You get |
|---|---|---|
| advise-ads | You have a question about strategy, targeting, bidding, budget, or whether to stop or scale something | An answer from Corey Haines' playbooks, with his thresholds as starting points and our Meta rules on top |
| start-paid-work | You name a paid job in plain words, or don't know which tool to use | Where things stand in three lines, then the right tool with the client's files loaded |

`glossary.md` holds one name per thing. Every tool reads it.

## Client folder
One folder per client, in the folder you work from, outside this plugin: `clients/<company>/`.

- `log.md` - what happened with this client, one line per session, newest first. Account changes go in `projects/optimise/changelog.md` instead.
- `wiki/` - what is true about the client. `context.md` for what every channel shares, one channel file per channel, and `brand/` with the four brand files.
- `raw/` - anything as received, never edited. `performance/meta`, `google`, `linkedin`, the CRM exports in `crm/`, `budget/` (one sheet per month), `creative/`, `voc/` (reviews, calls, tickets), `campaigns/` (older history), `strategy/`, `brand/`.
- `projects/` - the work, one folder per piece: `audits/`, `strategy/`, `analyses/`, `campaigns/` (a board plus one folder per campaign), `reports/`, `optimise/`.

Channels are files and names, never top-level folders.

## Rules that hold everywhere
- The brief is approved by a named person before anything is built.
- A launch check runs before launch.
- Missing data stays blank. Never an invented number.
- Read only in ad tools. Every change to an account is a draft for a person to apply.
- Numbers come from a script, never from the model.
- Small counts are direction, not proof: under about 20 on either side, show counts, not percentages.
- A skill never hard-codes a client fact. It reads the client folder.

## Your own versions
When you switch the plugin on, it asks for an optional folder with your own templates. Leave it empty to use the built-in ones.

A file at the same path as a built-in one is used instead of it. For example, `<your folder>/skills/write-campaign-brief/references/brief-template.md` replaces the brief template, and `<your folder>/skills/design-document/template.html` gives your pages your own look. For build-brand-brain, write `<your folder>/skills/build-brand-brain/own-method.md`. For audit-google, `<your folder>/skills/audit-google/references/benchmarks.md` adds a table with your own benchmarks. It never changes a result. start-paid-work opens your `<your folder>/playbooks/paid-strategy-one-pager.md` before the built-in one. For the other playbook pages, name your file when you ask.

If you installed from the terminal and it did not ask, run `claude`, type `/plugin`, open the Installed tab, select paid-os and choose Configure options. Pick your folder there, then start a new session.

## Sources
Work copied whole sits untouched in `references/original-<author>/`, with its license next to it.

- Corey Haines, [marketingskills](https://github.com/coreyhaines31/marketingskills) (MIT): advise-ads (his `ads` and `attribution` skills, with links pointed at paid-os tools), copy, form, CRO and testing files in build-optimise-landing-page, set-up-tracking, the Google Search playbook and ad format, the audit guardrails, how to read Google Ads data (also report-google, with the weekly scorecard and the check order), the Meta creative formats and the other reference files of build-write-creative, the tired-ad rule in brief-creative and analyse-creative (he adapted it in part from Ivan Falco), parts of update-client-context, build-brand-brain and build-campaign, the check order and the Meta decision system behind report-meta (which he adapted in part from Ivan Falco), the check order behind report-linkedin, bid steps and match types in decide-weekly-changes, and part of "When to act" in the strategy one-pager.
- Nick Christensen, [paid-ads-context](https://github.com/nickyc1/paid-ads-context) and [ship-icp-ads-automate-monitoring](https://github.com/nickyc1/ship-icp-ads-automate-monitoring) (MIT): parts of update-client-context, build-brand-brain and build-campaign. His [ad-creative](https://github.com/nickyc1/ad-creative) (MIT): character limits, the Meta upload columns and the five lines above an ad in build-write-creative. His [google-ads-manager](https://github.com/nickyc1/google-ads-manager) and [google-ads-agent-playbook](https://github.com/nickyc1/google-ads-agent-playbook) (MIT): mine-search-terms. His [weekly-ops-review](https://github.com/nickyc1/weekly-ops-review) (MIT): the one-page shape of report-meta, report-google and report-linkedin. His [google-ads-agent-playbook](https://github.com/nickyc1/google-ads-agent-playbook) also leads decide-weekly-changes. His [paid-channel-recap](https://github.com/nickyc1/paid-channel-recap) (MIT), with weekly-ops-review: the report pattern in design-document.
- Rebecca Rae Barton, [claude-marketing](https://github.com/thatrebeccarae/claude-marketing) (MIT): audit-meta, the Meta fatigue numbers in analyse-creative, scan-competitor-ads, the brand split and the ad and page quality checks in audit-google, and the waste rule in mine-search-terms.
- Credited inside advise-ads, in Corey's own files: [claude-ads](https://github.com/AgriciDaniel/claude-ads) by Daniel Agrici (MIT), Ivan Falco, Marek Dąbrowski, Dara Denney and ECHELONN.
- Learned from: Silvio Perez, [AdConversion](https://www.adconversion.com), for audit-google and report-google. Nothing from his audit is reproduced here.
- Ivan Falco, [ads-skills](https://github.com/ivangfalco/ads-skills) (MIT + Commons Clause): the LinkedIn rules, audit-linkedin, report-linkedin's weekly checks and penetration, the LinkedIn part of decide-weekly-changes, the LinkedIn fatigue rule in analyse-creative, the LinkedIn part of build-campaign, the LinkedIn checks in close-campaign and one sign to add money in the strategy one-pager, and `playbooks/conversation-ads.md`. Several of Corey's playbooks in advise-ads are adapted from him too. The Commons Clause means nobody may sell this, or a service built mainly on it.
- Fiera, [google-ads-rules](https://fiera.digital) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)): the Google setup traps in `playbooks/signals.md`, translated and shortened.
- Anthropic, frontend-design and design-critique (Apache-2.0): build-optimise-landing-page.
- [mardab96 landing-pages-claude-skills](https://github.com/mardab96/landing-pages-claude-skills) (MIT, AdLume): message match, objection map and form check.
- [Magdoub claude-wireframe-skill](https://github.com/Magdoub/claude-wireframe-skill) (MIT): the wireframe format.
- [Harry Dry, Marketing Examples](https://marketingexamples.com/landing-page/guide): the page order, summarised in our words.
- Google, Meta, LinkedIn and HubSpot help pages, linked where each rule is used.
- Everything else is my own method.

## License details
My own parts are MIT, as said at the top. Work by other people keeps its own license:

- **Copied folders** (`references/original-<author>/`) and files credited to someone else: the license named in Sources, next to the copy.
- **Ivan Falco's work and the parts built on it** (MIT + Commons Clause): nobody may sell these, or a service built mainly on them. [His license](skills/audit-linkedin/references/original-falco/LICENSE) covers:
  - `playbooks/conversation-ads.md`
  - in `skills/advise-ads/references/`: `abm-playbook.md`, `b2b-paid-playbook.md`, `google-search-playbook.md`, `linkedin-b2b-playbook.md` and `meta-decision-system.md`, and their copies in `original-corey/`
  - `skills/audit-linkedin/` and `skills/report-linkedin/`
  - `skills/write-campaign-brief/references/linkedin.md` and `linkedin-execution.md`
  - `skills/build-campaign/scripts/linkedin_build.py` and the LinkedIn parts of `skills/build-campaign/SKILL.md`
  - the LinkedIn parts of decide-weekly-changes, analyse-creative and close-campaign, and any other line that credits him, such as in `playbooks/signals.md` and `playbooks/paid-strategy-one-pager.md`
- **Fiera's Google setup traps** in `playbooks/signals.md`: CC BY 4.0, translated and shortened.

## About this project
This is a personal project. It is not affiliated with, or endorsed by, any employer or client, past or present, and contains none of their data or confidential material.
