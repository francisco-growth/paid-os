# paid-os glossary

One name per thing. Corey's skills (advise-ads, build-write-creative) are not renamed and keep their own words. This file translates, so Claude treats his word and ours as the same thing. Every paid-os skill reads it.

## Creative terms
Built from Motion's tagging, Segwise's tag taxonomy, Jon Loomer on Meta's creative diversification, Corey, and Falco. Six terms; the first five are the fields of the ad name, id_format_style_concept_iteration_hook. Worked examples: a spend-management card's Xero ad, 001_static_product-shot_xero-integration_phone-card_card-integrates-with-xero; an ad for switching bill payment tools, 002_static_before-after_bill-pay-switch_old-computer_bill-alternative.

Every value in a name: as short as possible - ideally 1-3 words, 5 at most, lowercase, words joined by hyphens.

- **Format**: the container the platform serves. Examples: static, video, carousel (Meta); LinkedIn adds document, thought-leader, conversation. Not: ugc or before-after - those are styles. Industry: Meta's "ad format", Segwise's "creative type".
- **Style**: the visual approach - how the idea is shown or who is on screen. Examples: before-after, product-shot, ugc, founder, screen-recording, us-vs-them. Not: a colour or background (that is an iteration), not the container (that is the format). Industry: Motion "visual format", Segwise "production style", Corey "visual style", Falco "concept type" - one idea, four names; we say style. The ~50 formats in build-write-creative's meta-creative-formats.md are mostly styles.
- **Concept**: the big idea - often the product or the problem. Examples: xero-integration, bill-pay-switch, month-end-close. Not: how it looks (the style) or the scene (the iteration). Industry: Corey "concept/angle", Segwise "the underlying idea a creative belongs to".
- **Iteration**: how this version shows the concept - the scene, object, person or layout. Examples: phone-card, old-computer, cfo-midnight. Not: a new big idea or a new style - either makes it a challenger. Industry: Motion "variant", Corey "execution".
- **Hook**: the first thing read, or the first 1-3 seconds of a video; it decides who stops scrolling. Examples: card-integrates-with-xero, bill-alternative, still-closing-at-midnight. Not: the headline under the image (a copy field). Industry: the same word in Motion, Segwise, Falco and Corey.
- **Challenger**: a new concept or a new style, tested against the current winner (the champion). Examples: bill-pay-switch as ugc instead of before-after (new style); xero-integration as before-after instead of product-shot (new style); a new concept, multi-currency (new concept). Not: a new iteration, hook or copy on the same concept and style. Industry: "champion vs challenger" (classic testing term), Motion "net new concept".
- **Iteration or challenger?** Changed the concept or the style: a challenger. Changed only the iteration, the hook, the format or the copy: an iteration.
- **Intro copy**: the text above the creative. Meta calls it primary text. Corey: "body copy".
- **Headline**: the line under the creative that explains the value of the click. Separate from the hook and from intro copy.
- **CTA**: what the click does. Platform CTA is the button. Creative CTA is optional text.
- **In-creative copy**: text inside the image or video.
- **Copy variation**: an alternative for one copy field (intro copy, headline or CTA). Each field is its own thing.

## Client folder terms
- **Creative Tracker**: one row per ad ID saying what the ad is (the five name fields, copy, sizes, links), no status and no results. A sheet shared with the creative team; the client folder keeps its export, `raw/creative/creative-tracker.csv`, re-pulled whole each time.
- **Channel file**: `wiki/meta.md`, `wiki/google.md`, `wiki/linkedin.md`. One per channel that runs, all on one template with six sections. What every channel shares stays in `wiki/context.md`. Nick: "account config".

## Google terms
- **Campaign theme**: what a Search campaign buys - brand (searches for the company), non-brand (searches for the problem or category, written nonbrand in names) or competitor (searches for a competitor or "alternative").
- **Visibility**: impression share - the share of the auctions you could have shown in where you did. What is missed splits into **lost to rank** (the ad ranked too low: Quality Score or bid) and **lost to budget** (the money ran out). Google: Search impr. share, Search lost IS (rank), Search lost IS (budget).

## Campaign loop terms
- **Creative brief**: what the creative team makes next, written from the creative read (brief-creative). Not the campaign brief (`brief.md`, write-campaign-brief), which opens a campaign.
- **Brief approval**: the first gate. A named person approves the brief before anything is built.
- **Launch check**: the second gate. build-campaign checks the ads and the plan before launch and writes `launch-check.md`. Never call it gate check or quality check.

## Order of testing, highest impact first
Concept and style (challengers), then hook, iteration, format, then copy fields: intro copy, headline, CTA. Corey's creative testing hierarchy and Falco's iteration order (hook, visual, format, copy), with our names.

## Terms we do not use
Defined here so the confusion does not come back.
- **Message**: what the ad argues, the problem or benefit ("month-end close takes too long"). Motion: messaging theme. Not a field: the concept name already carries it.
- **Angle**: Corey's and Segwise's word for the message or the concept. Ambiguous between the two, so not used.
- **Visual format**: Motion's word for style. Too close to format.
- **Creative version**: a smaller variation inside an iteration. Dropped; a small change is a new iteration.
