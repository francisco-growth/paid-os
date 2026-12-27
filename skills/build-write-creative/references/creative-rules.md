# Creative rules on top of Corey

Our own rules, plus Meta's published specs. Read them with `glossary.md` at the root of the plugin before making or changing creative. They add to Corey's files.

## Meta safe zones (9:16 Reels and Stories)
Meta puts profile, CTA and captions on top of the creative. One 9:16 asset runs in Stories and Reels, so design every 9:16 asset to the Reels margins: top 14%, bottom 35%, sides 6% (1440x2560: 358 / 896 / 86px; 1080x1920: 269 / 672 / 65px). Stories alone needs only 20% at the bottom. Key content centred. Final check in the Ads Manager safe-zone preview. This overrides the safe band in `short-form-video-specs.md` for Meta; that band is for TikTok.
- Feed 4:5 is 1440x1800. Reels and Stories 9:16 is 1440x2560.
- Carousel 1:1 (1080x1080): keep critical elements out of the top 12% (about 130px).
- Default placements: Feed, Reels, Stories.
- Meta does not need a 1:1 for image or video by default, only for carousels. The low-impact placements that require it (Marketplace, search results, right column, in-stream) are excluded. So are Facebook Business Explore, Ads on Facebook Reels (the overlay) and Audience Network, whose images run 1.91:1 to 1:1. The first two are excluded at ad set level, account controls do not offer them. Rule: exclude a placement whose images take neither 4:5 nor 9:16; Business Explore and the overlay do accept 4:5 or 9:16 video. Third-party specs, checked 2026-12-22, and they disagree in places, so the Ads Manager preview decides. Facebook Reels itself (9:16) stays.
- Ads Manager's upload flow asks for 1:1, 9:16 and 1.91:1 and assigns 1:1 to Feeds, but Meta's Ads Guide lists 4:5 (1440x1800) for Feed. Upload the 4:5 through placement customisation. Source: Jon Loomer, last updated 2025-03-06, so check the current flow in Ads Manager.

## LinkedIn ratios
Our own defaults, last checked 2026-11-05. They override the ratio tables in `generative-tools.md`, and the Meta feed 1:1 in `advise-ads/references/platform-setup-checklists.md`.
- Static and video: 1:1 (1200x1200) is the main asset, it serves on desktop and mobile.
- 4:5 (1200x1500) is an optional add-on. It serves on mobile only, so never ship it alone without saying so. The Meta 4:5 master can be re-exported at this size, static under 5 MB.
- 9:16 is optional, for vertical-native video only.
- Carousel: 1:1 (1080x1080), 2-10 cards, 10 MB total.
- Document: A4 portrait or 16:9 landscape PDF. The first page previews as a 1:1 crop, so keep its title centred.

## What each part of an ad is for
The image shows, the text explains. Do not say the same message twice. One ad, one message, one problem, one outcome. Design mobile first.
- **Creative**: stop the scroll and carry the idea. One clear visual idea, high contrast, simple composition. Avoid dense screenshots, several ideas, meaningless stock.
- **In-creative copy**: make the idea legible at a glance. Short, scannable, large enough on mobile. Avoid sentences and paragraphs, and avoid repeating the headline.
- **Intro copy**: earn attention, not the click. The first line must work alone, one idea, human language over marketing language. Test: if someone reads only the first line, do they know why the ad is relevant to them?
- **Headline**: explain the value of the click. Complements the intro copy, does not repeat it. A benefit, outcome or resource description. Neutral over hype. Avoid slogans and vague statements.
- **CTA**: make clear what happens after the click. Clarity is mandatory, being explicit is not. Explicit for offer-led ("Get the CFO playbook"), implicit for awareness ("See how teams prove ROI"), none for trust or point of view.

## Hook has three jobs
Stop the scroll (contrast, motion, a recognisable problem, a bold statement). Qualify the audience (name a role, workflow or situation so the right people recognise themselves). Create instant clarity (understood within seconds, even without the caption).

## Output shape for Meta and LinkedIn
Meta is a creative-led channel: the visual carries the idea, copy supports it. Do not output copy grouped by angle with descriptions. Output per concept, in this order:
1. **Concept**: one problem, one outcome.
2. **Hook**: names the role, workflow or situation so the right people recognise themselves, and works within seconds.
3. **Visual idea**: one idea, product UI or a recognisable work moment, no stock.
4. **In-creative copy**: a few words, the outcome, readable on mobile. Does not repeat the headline.
5. **Intro copy**: the first line works alone. One idea, human language.
6. **Headline**: the value of the click, neutral. Does not repeat the intro copy. Check against the limits in `build-campaign/references/ad-formats.md`.
7. **CTA**: platform button, plus creative CTA only if the stage needs one (explicit for offer-led, implicit for consideration, none for trust).
No description field. Without a creative brief, start with 3 concepts and one copy set each. Add copy variations (2-3 headlines, 1-2 intro copies) only on the concept that wins.

## Concept and iteration
- Concept: the master idea, for example "easy setup" vs "integrations" vs "saves time". Test big directions here first.
- Iteration: a different execution of one concept, for example UI-led vs person-led vs illustration-led.
- Copy variations come last: alternatives for intro copy, headline or CTA on the same creative.
Test order and naming: see `glossary.md` at the root of the paid-os plugin.
