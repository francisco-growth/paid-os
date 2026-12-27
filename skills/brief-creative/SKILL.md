---
name: brief-creative
description: "Writes the creative brief for the next batch of ads of one campaign on Meta or LinkedIn, from a creative read that already exists: which concepts to grow, which to replace, how many ads of what. Directions and counts for the creative team, not finished copy. A second agent checks it, then it stops for approval. Use when someone says \"brief creative\", \"creative brief\", \"brief the creative team\", \"what ads do we make next\", or after a creative read. Not the campaign brief: that is write-campaign-brief."
---

# brief-creative

The read says what happened. The brief decides what to make next.

## Your own versions
Private folder: `${user_config.private_folder}`

- If that line shows a real folder, look there first for each file this skill opens from its own `references/`: same path, `<private folder>/skills/brief-creative/references/<file name>`. If the file is there, use it instead of the built-in one.
- If the line is empty or still shows a `${...}` placeholder, there is no private folder. Use the built-in files and don't mention it.

## Start from the read
The newest `clients/<company>/projects/reports/<channel>-creative-<end date>.md`, or the read the user names. It must hold, for one campaign: the dates, the conversion it is judged on, the target or average it is judged against, and spend, conversions, cost and colour per concept and per ad.

- **No read:** stop and say so; analyse-creative makes it. Never build one from the exports here.
- **A part is missing**, such as the week by week table: write the brief from what is there and name the gap in chat.
- **Several campaigns in one read:** one brief per campaign. Take the one the user names. If they name none, take the one with the most flags and say so in one line.

## Read next
- `references/creative-brief-template.md`: the rules, then the template
- `${CLAUDE_PLUGIN_ROOT}/glossary.md`: format, style, concept, iteration, hook, challenger
- `${CLAUDE_PLUGIN_ROOT}/skills/build-write-creative/references/creative-rules.md`: sizes and safe zones per channel
- `wiki/context.md` and `wiki/<channel>.md`: audience, offer, naming, and the client's guidelines page if there is one
- `wiki/brand/`, if it exists: pains, words, voice, look
- `raw/creative/creative-tracker.csv`: what each ad is, its button and its preview link
- `brief.md` in the campaign's folder, if it exists: offer, button, proof
- `projects/campaigns/*/results.md`: concepts that ran before, and what they did

## If something is missing
- **No tracker:** name the ads as the read does, leave the preview links `[fill]`, and mark what you can't confirm about an ad "(from its name)".
- **No brand files:** the audience comes from context.md. Say once that build-brand-brain would help.
- **No customer words:** say so in the brief. Never invent a quote.
- **No guidelines page, or it won't open:** sizes come from `creative-rules.md`. Say which one you used.
- **A delivery date or an owner nobody gave:** `[fill]`. Don't stop to ask.

## Write
1. Follow the template. Save to `projects/campaigns/<campaign>/creative-brief-<date>.md`, where `<date>` is the day after the read's last day.
2. A brief with that date is already there: leave it as it is, write `creative-brief-<date>-v2.md`, and say in one line what differs.

## The second pair of eyes
Before the user sees the brief, start the paid-os:checker agent on the saved file. This skill has no script, so there is no command to give. Give it:
- the file path, this SKILL.md and the client folder
- the files that hold the facts, by path: the creative read first, then every other client file you opened (context.md, the channel file, each brand file, the Creative Tracker, the campaign's `brief.md`, each `results.md`)
- the rules: `references/creative-brief-template.md`, `${CLAUDE_PLUGIN_ROOT}/glossary.md` and `creative-rules.md`
- nine things to look for on top of its own list:
  - a number that is not in the file it is credited to, has the wrong dates, or lost its "low volume" mark
  - counts that differ between the overview, the deliverables and the total line
  - an iteration called a challenger or the other way round, against the glossary and the tracker
  - new ads for a concept the rules say to replace or leave alone
  - a concept this batch grows that did badly in another campaign of the read, with no word about it
  - a claim, a number or a customer with no source, also when an old ad already says it
  - a "Why" over 40 words, or more than four lines under the deliverables
  - a size that is not in the guidelines
  - a launch date, a budget, or an ad to pause

Don't tell it which lines you doubt. Fix every "wrong" and "no evidence" it returns, in every place that holds the line. A mistake in the read itself is not yours to fix: show it to the user.

## Stop
- One line in the client's `log.md`.
- Show the batch in short, every `[fill]`, and the checker's list with what you fixed.
- Offer the page in one line: "Want it as a page for the creative team? (design-document)". Make or publish no page before a yes; if nobody can answer, there is no yes.
- The brief is a draft until a named person says yes. Then: `status: approved`, their name and the date. Never approve it yourself.

## What happens with it
- The creative team makes the ads.
- For a new campaign, write-campaign-brief names this file in its Sources. build-campaign then reads it as it is and writes the ads from it.

## Rules
- Every result comes from the read, a `results.md` or the brand files, word for word. Never recompute, recolour or add a flag.
- No invented claims, numbers or testimonials. Say where each idea comes from.
- No launch date, no pause and no budget: those belong to the person who runs the account.
- Directions, not finished copy.

## Sources
- Francisco's own method: the brief's order, the counts and the challenger share.
- Corey Haines, marketingskills (MIT), adapted by him in part from Ivan Falco's ads-skills: what to do with a tired ad. His license is in `references/original-corey/`.
- The creative terms and their sources: `glossary.md`.
