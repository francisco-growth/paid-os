---
name: update-client-context
description: Create or update the context files for one B2B SaaS company (client or practice company) - wiki/context.md for what every channel shares, plus one channel file per channel that runs (meta.md, google.md, linkedin.md). Every other paid-os skill reads them first. Use when starting work on a company, when asked to "set up context for X", or when paid-os outputs feel generic.
---

# update-client-context

Adapted from Nick Christensen's paid-ads-context (https://github.com/nickyc1/paid-ads-context, MIT) and Corey Haines' product-marketing skill (https://github.com/coreyhaines31/marketingskills, MIT). Ours: ranked goals, awareness levels, and one shared file plus one file per channel. Terms: `references/translation.md`.

## What it does
Writes `clients/<company>/wiki/context.md` (what every channel shares) and one channel file per channel that runs: `wiki/meta.md`, `wiki/google.md`, `wiki/linkedin.md`, all on the template `templates/channel-file.md` (same six sections: accounts and access, structure and naming, conversion events and tracking, targets for the channel, report settings, rules). Other paid-os skills read context.md plus the channel file for the channel in play, so you never re-explain the company.

## How to run
1. Ask which company. Create `clients/<company>/` with `wiki/`, `raw/` and `projects/` if missing (layout: `${CLAUDE_PLUGIN_ROOT}/README.md`, Client folder).
2. Ask which channels run. If `wiki/context.md` or a channel file exists, read it, confirm or update. If not, fill the sections below one question at a time. Use public info first (website, LinkedIn, Ad Library) and only ask for what cannot be found. Mark guesses as "(guess)".
3. Write context.md, then one channel file per channel from `templates/channel-file.md`. A fact that belongs to one channel goes in its channel file, never in context.md. Rough is fine. Unknown = "unknown", never invent.

## context.md sections

### 1. Business and ICP
Company, URL, what they sell (one paragraph), stage/ARR band, ACV and sales cycle length, anti-ICP, top 3 competitors with URLs.
- Company ICP: geography, industry, company size, stage.
- Buyer persona: function, seniority, job titles.
- Segments (2-3): which ICP + persona, and their awareness level (problem aware, product aware, conversion).

### 2. Accounts and access
Shared systems only: CRM (HubSpot/Salesforce) and its exports, GA4, website and form tool. One line per channel that runs, pointing to its channel file. Ad accounts live in the channel files.

### 3. Goals, targets and guardrails (B2B)
- Business goals, ranked (do not treat as equal). Each with an outcome KPI + target (lagging, e.g. qualified pipeline, CAC payback) and a leading KPI + target (earliest signal, e.g. qualified lead rate, SQO rate).
- Max affordable CAC: payback ceiling x monthly revenue per customer x gross margin.
- Baselines: the company's own history for the primary and secondary KPI. Industry averages only as a fallback, labelled as such.
- Guardrails: total monthly budget cap, what counts as a qualified lead, target lead-to-SQL rate. Channel budgets and cost per SQL targets go in each channel file (section 4); they are channel signals, not CAC.

### 4. Tracking and attribution
Shared rules only: stage definitions (lead / MQL / SQL / opportunity), which attribution source is trusted (CRM first-touch, platform, other), the UTM convention every channel follows, join key to the CRM. Each channel's events, attribution window, CAPI or offline conversions and its CRM feedback (live is not the same as working) go in its channel file, section 3.

### 5. Brand voice and creative rules
Tone (3 words), real lines the company has shipped, hard nos, proof they can use (real customers, numbers), offers that exist (demo, trial, guide, benchmark).

### 6. Constraints
Who approves ads, compliance limits, anything the company will not do.

### 7. Cadence
Review rhythm, tentpole events, known upcoming launches.

### 8. Objections
Top 3 reasons buyers say no or stall, each with the answer. Feeds objection-handling ads in advise-ads.

### 9. Switching reasons
Why buyers leave their current tool for this one, and what keeps them stuck or worries them about switching. Take it from reviews that mention switching. Feeds "reasons to switch" ads in build-write-creative.

### 10. Customer language
How customers describe the problem and the product, verbatim, with the source. Words to use, words to avoid. Feeds build-write-creative's grounded inputs. If it grows past a few lines, move it to `raw/voc/customer-language.md` and link it here.

### 11. Reporting (all channels)
The settings every report script shares, as `- key: value` lines so the scripts can parse them: timezone, currency, trend_weeks, trend_months and the CRM columns (crm_created, crm_source, crm_source_detail, crm_sql_date, crm_deal_amount, crm_first_conversion, crm_content, crm_employees, icp_employees). Each channel's own settings (conversion columns, naming, its CRM source values, targets) go in its channel file under Report settings. Copy the blocks from `templates/report-settings.md` and fill them, names unchanged. Unknown stays "unknown".

## Rules
- Facts only. Do not invent numbers, customers or quotes.
- No length limit, but try to keep each file short: one line per fact. When one topic gets very detailed (brand, customer language, research), move it to its own file in the client folder and link it from context.md.
- Every channel file uses the template's six sections, in order, even when one says "unknown".
- Update the file when a skill output reveals a wrong assumption.
