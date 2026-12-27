---
name: build-campaign
description: "Builds one paid campaign on one channel from an approved brief: the plan, the ads and the launch check, in the campaign's own folder. Meta also gets a bulk upload file, Google Search a Google Ads Editor import file, LinkedIn a Campaign Manager setup checklist. A second agent checks it, then it stops and a person launches. Use when someone says 'build the campaign' or 'build <campaign>', or right after a brief is approved. No approved brief: use write-campaign-brief first."
---

# build-campaign

From an approved brief to a campaign ready to load, never further.

## Your own versions
Private folder: `${user_config.private_folder}`

- If that line shows a real folder, look there first for each file this skill opens from its own `references/`: same path, `<private folder>/skills/build-campaign/references/<file name>`. If the file is there, use it instead of the built-in one.
- If the line is empty or still shows a `${...}` placeholder, there is no private folder. Use the built-in files and don't mention it.

## Before anything
1. Read `clients/<company>/projects/campaigns/<campaign>/brief.md`. It must say `status: approved`, with a person's name and a date. If not, stop and say so. Never approve it yourself.
2. Read in full:
   - `${CLAUDE_PLUGIN_ROOT}/glossary.md`
   - `clients/<company>/wiki/context.md` and `wiki/<channel>.md`
   - `clients/<company>/wiki/brand/`, if it exists
   - every file the brief's Sources and Setup name, such as a creative brief
   - the last closed campaign's `results.md`, if there is one
   - `references/ad-formats.md`, `references/ad-copy.md` and `${CLAUDE_PLUGIN_ROOT}/skills/build-write-creative/references/creative-rules.md`
   - the references for the channel, named below

## If something is missing
- **An open or `[fill]` line in the brief:** carry it to the plan's launch day list with an owner, or "owner open". Never fill it yourself.
- **No customer words anywhere:** write the ads from the brief's message and mark them "no customer words". Never invent a quote.
- **No brand files:** the audience and the message come from the brief, the voice from `references/voice-rules.md`.
- **No channel file:** names and tracking come from the brief. Say that update-client-context would fix it.
- **An older brief with fixed check dates, or a scale line on platform numbers:** keep its thresholds and tell the person which lines differ from "When we act" below. The brief itself changes only with their yes.

## Step 1: plan.md
Everything comes from the brief and the channel file. Nothing new is decided here. For every channel the plan holds:
- the names of the campaign, ad sets or ad groups, and ads, from the channel file
- budget, dates, audience and exclusions, copied from the brief
- tracking links as the channel file sets them, with utm_campaign = the campaign name, so results reach the CRM
- **when we act:** the brief's stop and scale lines, word for word, then these three rules:
  - Read them every day from day 2. We act the day a line is met. No line waits for a later check date.
  - They are recommendations a person approves, never automatic.
  - Money is added only on SQLs in the CRM, never on platform numbers alone.
- launch day: what gets paused, replaced or fixed, and who does it
- tracking: the test conversion that arrived, or "not tested" and a pointer to set-up-tracking

Then the channel's own part:

**Meta.** Follow `references/meta-execution.md`: objective, targeting, value rules, structure, format and concepts.

**Google Search.** Follow `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/google-search-playbook.md` (Corey Haines) for structure, match types, negatives and bidding:
- 5 to 15 keywords per ad group, one intent, one landing page. The same keyword never sits in two ad groups.
- Negatives on the campaign: the brief's list. Corey's starter words, the brand outside brand campaigns and the newest `projects/optimise/search-terms-*.md` for the theme fill it when the brief names none. When it does, what is missing is a question for launch day. On an ad group, only where they send a search to its right home.
- The bid strategy now, and the number of lead conversions a month that moves it to the next.
- Location on Presence. Search Partners and Display off.

**LinkedIn.** Follow parts 4 to 7 of `launch-checklist.md` (Ivan Falco, in `${CLAUDE_PLUGIN_ROOT}/skills/audit-linkedin/references/original-falco/linkedin-ads/knowledge-base/`):
- per ad set: objective, audience table word for word from the brief, audience size, Audience Expansion and Audience Network off
- who the last read or audit says to leave out. If the brief doesn't have it, it is a question for launch day, not a change
- bidding by phase and even rotation, each with the date it changes. These are settings: they never delay a stop line
- tracking on every ad: utm_source=linkedin, utm_medium=paid_social, utm_campaign = the campaign name, utm_content = the ad name
- the conversion or Lead Gen Form, and how it reaches the CRM
- retargeting audiences to create before launch, because they only collect people from the day they exist

## Step 2: copy.md
Write the ads, then score each one with `references/ad-copy.md`: 1 to 5 on the customer's words, leading with the outcome, and voice. Cut anything under 4, say why, and write another in its place.

- Write every ad in the plan, in full, under its ad name. Never a sample or a summary.
- An ad the brief carries over from an older campaign keeps its text, copied from the Creative Tracker and marked "carried". Text you can't find stays open. Score it too, but don't cut or rewrite it: under 4, or with a claim nobody can source, it goes on the launch day list as a question.
- Meta: text on the image, or the first 3 seconds and the script for a video. Then primary text, headline, button and scores.
- LinkedIn: image text, intro text, headline, description, button and scores. A document ad also gets its pages.
- One idea per ad. The offer and the button match the brief.
- Voice: `wiki/brand/voice-guide.md` and `vocabulary.md`. Without them, `references/voice-rules.md`.
- Every number, customer and quote comes from the brief's Proof line or the brand files. "None yet" there means no proof in the ads.
- What the ad says the product does comes from the brief, context.md or the brand files. In none of them: leave it out.

| Channel | What to write |
|---|---|
| Meta | 2 motion and 2 static per ad set, unless the brief says otherwise |
| Google Search | 2 responsive search ads per ad group, in the format of `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/rsa-output-spec.md` (skip its medical part), plus at least 4 sitelinks and 4 callouts. The ad group's own search words are in at least one headline |
| LinkedIn | 4 ads per ad set. The hook and the ask sit in the first 150 characters of the intro, where LinkedIn cuts it |

## Step 3: the file to load
**Meta.** Write `meta-bulk-upload.csv` as `references/ad-formats.md` sets out, one row per ad.

**Google and LinkedIn.** Write `campaign.json` from plan.md and copy.md, in the format at the top of the script. Then run it from the folder that holds `clients/`:

```
python -I ${CLAUDE_PLUGIN_ROOT}/skills/build-campaign/scripts/google_build.py clients/<company>/projects/campaigns/<campaign>
```

```
python -I ${CLAUDE_PLUGIN_ROOT}/skills/build-campaign/scripts/linkedin_build.py clients/<company>/projects/campaigns/<campaign>
```

The script counts characters and checks settings, links and budget. Never do that by eye. Fix every FIX and run it again. It then writes `google-editor-import.csv` or `setup-checklist.md`, with the campaign paused.

## Step 4: launch-check.md
Seven questions, yes or no, each with what you looked at. One "no" means fix it and check again.

1. **Brief.** Do the audience, offer and budget match the approved brief?
2. **Ads.** Did every ad score 4 or 5?
3. **Truth.** Is every number, customer and quote real, with a source?
4. **Match.** Do the ad, the page and the button promise the same thing? Open the page to answer.
5. **Settings.** Are the exclusions, locations and placements set right? For Google and LinkedIn, did the script pass?
6. **Tracking.** Did a test conversion arrive, counted on the real action and not on a button click?
7. **Names and links.** Are the tracking links and names right, so results reach the CRM?

What nobody has checked yet is "not checked", never "yes". List those as launch-day tasks with an owner. The campaign does not go live until each one is a "yes".

For LinkedIn, also go through part 8 of Falco's launch checklist.

## Step 5: the second pair of eyes
Before the user sees the build, start the paid-os:checker agent on the campaign folder. Give it:
- the files to check, by path: `plan.md`, `copy.md`, `launch-check.md`, and the file to load (`meta-bulk-upload.csv`, or `campaign.json` with `google-editor-import.csv` or `setup-checklist.md`)
- this SKILL.md and the client folder
- the files that hold the facts, by path: `brief.md` first, then `wiki/context.md`, `wiki/<channel>.md`, each file in `wiki/brand/` you used, and every other client file you opened (creative brief, Creative Tracker, search terms, audit, results, budget sheet, board, change log)
- the script command, for Google and LinkedIn, with `--check` at the end, so it writes nothing. For Meta, say there is no script
- the playbook rules: the channel's references named in step 1, `references/ad-copy.md`, `references/ad-formats.md`, `references/voice-rules.md` and `${CLAUDE_PLUGIN_ROOT}/glossary.md`
- five things to look for on top of its own list: anything in the plan that the approved brief does not hold, a line that makes us wait a set number of days before we read or act, a claim in an ad with no source, text or links that differ between copy.md and the file to load, and a "yes" in the launch check that nobody could have checked. Don't tell it which lines you doubt.

Fix every "wrong" and "no evidence" it returns, in every file that holds the line, and run the script again if `campaign.json` changed. A mistake in the approved brief itself is not yours to fix: show it to the user.

## Step 6: stop
- Board stage `reviewed`, with the result of the check. One line in the client's `log.md`.
- Show the plan in short, the ads that passed, every "no" or "not checked", and the checker's list with what you fixed.
- Make or publish no page before a yes.
- A person loads the campaign and says when it is live. Then: brief `status: running`, board stage `running`, one row in `projects/optimise/changelog.md`.

## Rules
- One campaign, one channel. A second channel is a second brief.
- Nothing is created or changed in an ad account from here.
- No budget, audience or offer that the brief does not hold.
- Examples inside the references belong to other companies. Never use their numbers as facts about this client.

## Sources
- Nick Christensen, ship-icp-ads-automate-monitoring and ad-creative (MIT): ad scoring, voice rules, character limits and the Meta upload columns. His files are in `references/original-nick/`.
- Francisco's own Meta execution step, built on top of Nick's.
- Corey Haines, marketingskills (MIT): Google structure, negatives, bidding and ad format, and the lines that sound written by a machine.
- Ivan Falco, ads-skills (MIT + Commons Clause): LinkedIn setup and launch check.
- Ours: the seven questions, when we act, and the two scripts.
