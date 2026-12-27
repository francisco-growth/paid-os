# Creative brief template

The brief for the next batch of ads of one campaign. The idea comes first: the creative team reads the concepts before the counts.

Copy the block at the end and fill every core section. An optional section goes in only when it helps the creative team. Delete the ones left out.

## How to fill it
- **Numbers.** From the read, quoted, never recomputed. Name the read's dates once, in Background. A result from another period or campaign carries its own source and dates. A count marked low volume keeps that mark.
- **Short.** The reader is a designer. Each "Why" is 40 words at most: the one result that matters most, with its source, and one past result if there is one. The lines under the deliverables are four at most. The rest of the evidence goes in chat, not in the brief.
- **Ideas.** First from the data: the winning concept, the green ads, a concept's past results. Then from the pains and words in `wiki/brand/`. Each row says where its idea comes from.
- **The other side.** When a concept this batch grows is red or has no conversions in another campaign of the same read, its first row says so, with the count.
- **One row per ad** in the overview, numbered. "What changes" names the new scene or hook in a few words, so the ad can be named later.
- **Counts, not names.** Ad IDs come back with the delivery, in the Creative Tracker.
- **Proof.** A number, customer or quote with its source, or "none yet". A claim in an old ad is not a source.
- **Offer and button.** From the campaign's `brief.md`. Without one, from the tracker rows of the ads this batch builds on.
- **Reasons, not orders.** "No new version of 018, it is tired and red" is fine. "Pause 018" is not: that is the media buyer's call.

## How many of what
A challenger is a concept the campaign has not run, or one of its concepts in a style it has not run in. It is tested against the current winner. An iteration keeps the concept and the style. Every batch mixes both.

This is guidance, not a formula. The read flags, the brief decides, and one line under the deliverables says why.

| The read shows | Lean to |
|---|---|
| Nothing special | About 1/3 challengers, 2/3 iterations of green concepts |
| One concept over 50% of spend | More than 1/3 challengers |
| New iterations of the main concept no longer improve it | More than 1/3 challengers |
| A concept with zero conversions at 2x target | A challenger in its place. No iterations of it |
| A new winning concept | More iterations of the winner |
| A tired ad, green or yellow | A refresh: the same concept made again, hook first, then visual, then format |
| A tired ad that is red, or whose CTR last week is 30% or more under its best week, or with frequency over 4 | No new version of that ad. The concept's green ads carry it |

- **The two tired rows.** The second one wins when both fit, even when the read says "refresh". Say so in the line under the deliverables, with the two weekly CTRs from the read.
- **Batch size.** What the client can make, when context.md says so. Otherwise about the number of ads live in the campaign.
- **Iterations** go to green concepts first, building on their cheapest ads. A yellow concept under 10 conversions keeps running for volume and gets no new ads yet.
- **A challenger that ran in another campaign** says so and quotes its result there.

## Sizes and copy
- **Sizes** come from the client's guidelines page, or `creative-rules.md` when there is none. Never from old ads.
  - Meta: static and video 4:5 and 9:16, carousel 1:1. A 1:1 static or video only when the campaign keeps the placements that need it.
  - LinkedIn: static and video 1:1, document A4 portrait or 16:9.
- **Copy per new ad:** 1 intro text and 1 headline, so the test is the creative. Copy variations come later, for an ad that is green, as their own row in a later brief.
- **No launch date.** The brief sets the delivery date only. A finished ad can wait.

## Template

```markdown
---
type: creative-brief
campaign: <campaign name, as in the read>
channel: <meta or linkedin>
read: <path to the creative read>
status: draft
owner: "<name, or [fill]>"
approved_by:
approved_on:
---

# Creative brief - <campaign> - <date>

**Owner:** <who wrote it> (brief), <creative team> (make). **Delivery by:** <date>. **Read:** <link to the creative read>.

## Concept overview
<One line: how many ads, how many of each kind, and which concepts get none.>

| # | Format | Concept | Style | Iteration or challenger | Builds on | What changes | Why (from the read or source) |
|---|---|---|---|---|---|---|---|

## Background
<One or two lines: the read's dates, the winner, the flags, what is being replaced.>

## Audience
<One line: who the ads speak to.>

## Visual direction
- Approach:
- Must include:
- Avoid:

## Copy direction
- Approach:
- Offer and button: <what they get, the button, where the click lands, and the source>
- Proof: <number, customer or quote with its source, or "none yet">
- Must include:
- Avoid:

## Inspiration
<Preview links of the green ads this batch builds on, plus any outside references.>

## Deliverables
| Rows | Channel | Format | Style | Concept | Iteration or challenger | Ads | Sizes | Copy per ad |
|---|---|---|---|---|---|---|---|---|

<Total ads, challengers (count and share), and which flags moved the mix.>

IDs come back with the delivery, one Creative Tracker row per ad, named by the rule in the channel file.

## Guidelines and specs
<Link to the client's guidelines page, or "paid-os creative rules".>

## Optional
- Hook ideas:
- Copy or script:
- Campaign context:
- Success metric:
```
