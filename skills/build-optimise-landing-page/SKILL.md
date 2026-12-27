---
name: build-optimise-landing-page
description: Builds a landing page for one paid campaign, or reviews an existing one to raise its conversion rate. Build mode goes from the approved brief and the ads to 3 live pages looked at, objections, form, copy, a black and white wireframe with that copy (stops for approval), HTML, a launch check and a second agent that checks the work, then offers a private page that is published only on yes; when the client has CMS page templates, it fills the template's fields per persona instead and sends them in as a draft. Optimise mode checks message match with the ad, page order, objections, form and design, then sorts findings into fix now, test or investigate, with a test-or-ship rule. Use when the user says "build the landing page", "landing page for <campaign>", "make the page for this ad", "why is this page not converting", "optimise this landing page", "review this page", or pastes a landing page URL for feedback.
---

# build-optimise-landing-page

Any landing page for one campaign's paid traffic (demo, trial, webinar, download), not only demo pages. Out of scope: SEO, homepages, pricing pages, multi-page sites, building CMS templates (the client's developers do that; filling them is in scope), popups, signup and onboarding flows, heatmap tools, tracking depth (set-up-tracking does that).

This file only sets the order and says which source runs each step. The sources are copied whole next to it and opened while it runs; [references/landing-page-method.md](references/landing-page-method.md) holds the page order (Harry Dry), the question bank, the findings format and the test-or-ship rule.

## Your own versions
Private folder: `${user_config.private_folder}`

- If that line shows a real folder, look there first for each file this skill opens from its own `references/`: same path, `<private folder>/skills/build-optimise-landing-page/references/<file name>`. If the file is there, use it instead of the built-in one.
- If the line is empty or still shows a `${...}` placeholder, there is no private folder. Use the built-in files and don't mention it.

## Pick the mode
- **Build**: there is a campaign and no page yet, or the user asks for a new page.
- **Optimise**: there is a page (a URL, an HTML file or a published Artifact). A page we just built goes through optimise before traffic goes to it.
- Unclear: ask in one line.

## Build mode
Outputs go in `projects/campaigns/<campaign>/landing-page/` in the client folder.

**Optional, advanced: only when the client already has page templates.** Most builds skip this. Never build or ask for a template to make a page. When `wiki/cms-templates.md` lists one for this page type, follow [cms-template-path.md](references/cms-template-path.md) instead of steps 4, 6, 7, 8 and 10 below. Step 9, the checker, still runs, on the fields files. The developers' template owns the form, layout and tracking; the skill writes one fields file per persona and sends it in as a draft. No file: the steps below as written.

| # | Step | What happens | Source | Importance |
|---|---|---|---|---|
| 1 | Read the client files | Brief, ads, buyer profile, last campaign's lesson, brand look | The client folder | Must |
| 2 | Look at 3 live pages | Pages of the same type, open and judged | Competitor ads, galleries or Google | Should |
| 3 | Map the objections | What stops buyers, from customer words only | mardab objection-map-builder, question bank | Must with customer words; one line without |
| 4 | Design the form | Every field feeds sales or reporting, or it is cut | mardab lead-form-sales-handoff-check, Corey form.md | Must when there is a form |
| 5 | Write the copy | Harry Dry order, headline carries the ad's promise | Method file, Corey copywriting | Must |
| 6 | Wireframe the page | The real copy in Magdoub format, message match, design-critique, STOP | Magdoub, mardab, Anthropic | Must |
| 7 | Build the page | Design plan, then one HTML file | Anthropic frontend-design | Must |
| 8 | Check before launch | Mobile, speed, form, tracking, message match and design-critique again | set-up-tracking, mardab, Anthropic | Must |
| 9 | Checker | A second agent reads the page and its files against the client's files | paid-os checker | Must |
| 10 | Offer the page | A private page, published only on yes; the link goes in the client's log | paid-os | Must |

1. **Read the client files.** `clients/<company>/wiki/context.md` (buyer profile, offers, CRM columns), `wiki/brand/` if it exists, the channel file (`wiki/<channel>.md`). The campaign folder: `brief.md` (approved by a named person; not approved: stop and say so) and `copy.md` (the ads). The lesson: `results.md` in the campaign folder, or the last closed campaign's on the same channel; it sets the page's job (what the form must check, what the page must filter out). The look: `wiki/brand/visual.md`; missing and the client has an existing design (its site, a Canva or Figma file, its ads): open it at desktop and 375 px and save its exact values (hex codes, font names, layout on phone and desktop) to `visual.md`, never guessed from a description, because a page built from an existing design comes out far better than one the model invents; no existing design: ask for one inspiration page, open it at desktop and 375 px, take layout and type feel only (never its colours, logo or words), and save the client's own colours, type and wordmark to `wiki/brand/visual.md`. Write what you found at the top of `research.md`, each item with its source.
2. **Look at 3 live pages** of the same page type (demo, trial, webinar, download), from whichever route finds them fastest: the client's competitors in the Meta Ad Library, clicking through to the page their ads send to (scan-competitor-ads does the search; best, because those pages are built for paid traffic); galleries of real landing pages (Landingfolio, Lapa Ninja, SaaS Landing Page) when competitors run no ads; a Google search for one specific kind of page. Open each page, keep it only if it is live and looks good, and note in `research.md`: what it puts first, its proof, its form, what it leaves out. Save the three links in the client's `wiki/brand/visual.md` under "Benchmark pages" so the next page of that type reuses them. Short on time: skip and say so.
3. **Map the objections** with [objection-map-builder](references/original-mardab/objection-map-builder/SKILL.md) on the customer words in `raw/voc/`, `wiki/brand/` and the brief. It refuses to build a map without customer words: then write one line in `research.md` that the page rests on the brief alone, and list the sales and customer success questions from the method file for the client to answer.
4. **Design the form** with [lead-form-sales-handoff-check](references/original-mardab/lead-form-sales-handoff-check/SKILL.md) (every field must feed routing, scoring, a report or a person, or it is cut; use its "if the data does not exist" path when sales criteria are missing) and Corey's [form.md](references/original-corey/cro/references/form.md) for field order and labels. Every field names the CRM property it fills (context.md) plus utm_campaign and utm_content from the ad's link; a field whose format differs from the CRM's is flagged for set-up-tracking. The page never shows a qualifying band (like a company size range) as copy: the ad does the filtering, the form asks a plain question, and routing happens after the form is sent.
5. **Write the copy** in `page-copy.md`, before any layout, because the words do the selling and message match can only be checked on the real headline.
   - Order: Harry Dry's ten parts from the method file, each section cut when nothing true fills it. Objections from step 3 go where the map places them.
   - Words: [Corey's copywriting](references/original-corey/copywriting/SKILL.md), [ai-tells](references/original-corey/copywriting/references/ai-tells.md) and [copy-frameworks](references/original-corey/copywriting/references/copy-frameworks.md). The headline carries the ad's promise. A claim with no source is left out, and the copy says what evidence would unlock it.
6. **Wireframe the page** (the black and white layout of the page with the real copy from step 5, before design).
   - Format: Magdoub's [template](references/original-magdoub/wireframe/templates/template.html) and [base.css](references/original-magdoub/wireframe/templates/base.css), copied into `landing-page/wireframe/`, following the structure and colour rules of his [SKILL.md](references/original-magdoub/SKILL.md): pure black and white, browser frame (class `mobile-frame` for the phone view), a form you can type into, small numbered notes under the wireframe saying why each block is there. Mobile first, because most paid social traffic lands on a phone: the phone view (375 px) comes first, then desktop. Two options only: Option 1 is the safe whole page, phone then desktop; Option 2 changes the first screen only (headline, proof, form), shown on the phone only, and says what it changes. Delete tabs 3 to 5 from the copy. Summary tab: the pick and why. Skip his first-run codebase research, the extra options and the colour agents: look comes in step 7.
   - Then run [paid-traffic-message-match-audit](references/original-mardab/paid-traffic-message-match-audit/SKILL.md) with the ads from `copy.md` against the wireframe's copy, and [design-critique](references/original-anthropic/design/skills/design-critique/SKILL.md) on a screenshot of it. Fix what they find, in `page-copy.md` and the wireframe, before he sees it.
   - **Stop. Show the wireframe screenshots (phone first), the file path, the pick and the message match result in the chat and wait for the user's OK.** Offer it as a private page; publish it only on their yes. Copy and order are approved here, together; look comes later. The stop holds when nobody can answer, in an unattended run too: end the run here, with step 7 not started. An instruction to leave open questions as `[fill]` is not an approval.
7. **Build the page** with [frontend-design](references/original-anthropic/frontend-design/SKILL.md). First open the existing design from `visual.md` again at 375 px and desktop and scroll it like a visitor, taking screenshots: judge fonts, layout and motion from the screenshots, not from its code (a code-only check misses animations). Check the web licence of any font that is not a free Google Font before building with it. Then a short design plan at the top of `page-copy.md` (direction, type, colour from `visual.md`, what stands out, how it echoes the ad), checked against the approved wireframe, then one self-contained `index.html`. Mobile first. The form shows a confirmation that says what happens next.
8. **Check before launch** in `launch-check.md`, each line pass or fail with how it was checked: mobile first (screenshot at 375 px, nothing cut off or overlapping, side margins on every section, the same left edge from header to footer on phone and desktop, first form field or CTA on the first screen; the phone screenshot goes in the chat report before desktop); speed (page weight and images; PageSpeed Insights once on a public URL); form (a test submission shows the confirmation); tracking (on a client site, the event fires once per send and reaches the CRM, via set-up-tracking; on an Artifact link, "not set: preview only"); message match and design-critique again on the built page; on a public URL, one check on a real phone too (buttons that open mail, WhatsApp or maps behave differently there). A fail is fixed before the next step.
9. **Checker.** Start the paid-os:checker agent on `index.html` (on the CMS path, on the fields files). Give it: the file, this SKILL.md, the client folder, `page-copy.md`, `research.md`, `launch-check.md`, `brief.md`, `copy.md`, `${CLAUDE_PLUGIN_ROOT}/playbooks/landing-page.md`, `references/landing-page-method.md` and `${CLAUDE_PLUGIN_ROOT}/glossary.md`. Fix every "wrong" and "no evidence" it returns, run the step 8 lines a fix touched again, and only then show the page, with the checker's list and what you fixed.
10. **Offer the page.** Show the file path and the screenshots, then offer `index.html` as a private page. **Publish only on the user's yes**, never before, and then put the link in the client's `log.md`. Say that live paid traffic needs the client's site or page builder plus set-up-tracking. When the page needs its own public address and there is no client site (the user's own project, a test page), offer Vercel: a private GitHub repo, a `.vercelignore` so only the page and its images go online, `noindex` unless it should be found, and every later change checked at 375 px before the push, since a push goes live within a minute. Nothing is pushed or put online without a yes.

## Optimise mode
Optimise writes findings and suggested copy and never edits the page, even when a fix is obvious or the file is at hand. Apply a fix only when the user asks for it, after saving a copy of the old file.

Output: `projects/audits/landing-page-<page>-<date>.md` in the client folder. When it goes to someone else, offer it as a page (design-document); make or publish no page before a yes.

| # | Step | What happens | Source | Importance |
|---|---|---|---|---|
| 1 | Open the page and the ad | Desktop and 375 px, next to the ad that sends traffic | paid-os | Must |
| 2 | Message match | First point where the page stops matching the ad | mardab message match | Must |
| 3 | Order and look | Harry Dry order, then design-critique | Method file, Anthropic | Must |
| 4 | Objections and form | Same as build steps 3 and 4 | mardab, question bank | Should, when there is a form or customer words |
| 5 | Drop-off by step | Click > page > form start > form sent > qualified lead, by script | Standing rule: numbers from a script | Only with data |
| 6 | Findings | Each one: fix now, test, investigate or fix tracking | Method file, Corey cro | Must |
| 7 | Test or ship | A/B test, ship and compare periods, or message test | Method file, Corey ab-testing | Must for anything marked test |

1. **Open the page and the ad** in the browser at desktop and 375 px. No ad: ask for it; message match cannot run without it.
2. **Message match** with [paid-traffic-message-match-audit](references/original-mardab/paid-traffic-message-match-audit/SKILL.md), one table per ad when several ads send traffic.
3. **Order and look**: walk the page against Harry Dry's ten parts in the method file (what is missing, what is out of order, what fails "would this help me sell in person?"), then [design-critique](references/original-anthropic/design/skills/design-critique/SKILL.md) on the screenshots.
4. **Objections and form**: objection-map-builder when customer words exist, lead-form-sales-handoff-check when the page has a form.
5. **Drop-off by step**, only with data in `raw/performance/` and `raw/performance/crm/`: ad click > page view > form start > form sent > qualified lead, computed with a short Python script, never in the head. Counts next to every rate; under about 20 at a step, counts only and no trend. The CRM is the judge.
6. **Findings** in the method file's format, sorted by impact then effort. For more ideas on a weak spot use [Corey's cro](references/original-corey/cro/SKILL.md) and [experiments.md](references/original-corey/cro/references/experiments.md); keep only ideas that answer a finding.
7. **Test or ship** on every row marked test, with the method file's rule, [sample-size-guide.md](references/original-corey/ab-testing/references/sample-size-guide.md) and the plan format of [test-templates.md](references/original-corey/ab-testing/references/test-templates.md) when an A/B test passes. Most B2B pages land on ship and compare periods: say so plainly.

Open the file with the summary: the page's biggest problem in one line, the fix now list, the tests that passed. Right under it, always a section "The ads and the page they send to": for each ad its primary text, its card headline and CTA, and its link (Ad Library link built from the Library ID, or the ad's own link); then the landing page URL, and say when several ads share one page. Without the URLs the reader cannot tell which ad and which page the audit is about. Last step, before the user sees the audit: start the paid-os:checker agent on the saved file (give it the file path, this SKILL.md, the client folder, `${CLAUDE_PLUGIN_ROOT}/playbooks/landing-page.md` and `references/landing-page-method.md` as the library files it follows), fix every "wrong" and "no evidence" it returns, then show the audit with the checker's list and what you fixed. Then one line in the client's `log.md`.

## Rules
- Missing data stays blank. Never an invented number, quote, logo or testimonial; a placeholder is marked `[fill]`. Exception: on a made-up test client (its context.md says so), invented logos with invented names are allowed, never a real company, and the page footer says it is made up.
- Numbers come from a script, never from the model.
- A skill never hard-codes a client fact: read the client folder.
- The page is a draft until the user approves it. Publishing it anywhere, the client's site included, and sending traffic are theirs.
- The source files in `references/original-*/` are opened, never edited. Each folder's SOURCE.txt says where it came from and what was left out.
