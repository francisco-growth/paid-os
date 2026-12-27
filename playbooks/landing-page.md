# How a B2B page converts paid traffic - playbook

## The answer in three sentences
- **Start from the ad, not the page:** the first screen repeats the ad's promise, and every section below answers a real buyer objection or gets cut.
- **Build:** Harry Dry's page order as a black and white wireframe, phone first, with message match and design checked before anyone sees it.
- **Optimise:** find the first point where the page stops matching the ad, then sort fixes into fix now, test or investigate. In B2B most changes ship and get compared over periods, because there is rarely traffic for an A/B test.

## Build in 4 steps
Before step 1: read the approved brief and the ads, and open 3 live pages of the same type (competitor ads in the Meta Ad Library, or a gallery). The page is built from customer words and the ad, so objections and form come before the layout.

| # | Step | Source |
|---|---|---|
| 1 | Map what stops buyers, from customer words only; with none, ask sales and customer success the question bank | mardab objection-map-builder |
| 2 | Cut the form to fields that feed routing, scoring, a report or a person | mardab lead-form-sales-handoff-check, Corey form.md |
| 3 | Write the copy, then wireframe it in Harry Dry's ten-part order, black and white, phone first, two options, stop for approval | Corey copywriting, Harry Dry, Magdoub |
| 4 | Build one HTML page, check message match and design again, then a second agent checks it | Anthropic frontend-design and design-critique, mardab message match, paid-os checker |

Optional, advanced: a team that builds many pages makes one page template with the form and tracking built in, then fills it per campaign or persona. AI can fill it through the CMS's MCP as a draft (Webflow, Framer and Sanity have one), so only the words change and nobody rebuilds the page. The skill's CMS template path does this.

## Optimise in 5 steps
Message match runs first, because the most common break is between the ad and the page, not inside the page.

| # | Step | Source |
|---|---|---|
| 1 | Open the page at 375 px and desktop next to each ad; find the first point where it stops matching | mardab paid-traffic-message-match-audit |
| 2 | Walk the page against the ten parts, then critique the screenshots | Harry Dry, Anthropic design-critique |
| 3 | Check objections and the form, when there are customer words or a form | mardab objection-map-builder, lead-form-sales-handoff-check |
| 4 | Sort each finding into fix now, test, investigate or fix tracking, high impact and low effort first; drop-off by step only with data, by script | Corey cro |
| 5 | Decide test or ship on every row marked test | Corey ab-testing |

## 3 rules to repeat
- Would this help me sell if I met the customer in person? If not, cut it. A section with nothing true to put in it is cut, not filled.
- A visitor decides in about five seconds whether this can help them, so clarity beats creativity on the first screen.
- If the answer is obvious or being wrong costs little, just fix it. The cost of being wrong sets how much rigor a test needs.

## Test or ship
- Obvious or cheap to be wrong: fix now.
- At least 500 clicks and 30 conversions per version, and a detectable lift under 30-40% in 4 weeks: A/B test, 2 to 6 weeks, no stopping early on a peek.
- Otherwise ship and compare the same number of weeks before and after; if the message is unclear, show it to about 15 target buyers who are not customers yet.

## Credits
- Harry Dry, Marketing Examples, free guide (page order and the first rule below): https://marketingexamples.com/landing-page/guide
- mardab96 landing-pages-claude-skills (MIT, AdLume): message match, objection map and form handoff.
- Mahmoud El Magdoub, claude-wireframe-skill (MIT): the wireframe format.
- Corey Haines, marketingskills (MIT): copy, form, cro, ab-testing and the approach behind the question bank.
- Anthropic frontend-design and design-critique (Apache-2.0).
- Test floors: our own judgement.
