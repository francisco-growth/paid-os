---
name: design-document
description: Turns a finished markdown document (audit, weekly or monthly read, campaign results, brief, 90-day plan, offer, analysis) into one self-contained HTML page that someone else can read alone. Fixes the structure first (verdict on top, plain headings with the conclusion under them), then gives each section the shape its content needs, in a neutral look or the user's own template. A second agent checks it, and nothing is published without a yes. Sent as a file or a PDF; not for slides, and not for landing pages. Use when someone says "make this HTML", "turn this into a page", "make a page of this", "design this document", says yes to a page another skill offered, or asks to make a document readable for someone else.
---

# design-document

Same look every time, never the same page every time. Colours and fonts are fixed by the template; the layout follows the content.

Scope: written pages the reader reads alone. Something the writer walks a buyer through is slides; something they edit and sign is an editable document.

Credit: the report pattern is Nick Christensen's (MIT). From [paid-channel-recap](https://github.com/nickyc1/paid-channel-recap): headings that name the topic, the conclusion as a bold line, coloured numbers in tables, a line between sections, recommendations last. From [weekly-ops-review](https://github.com/nickyc1/weekly-ops-review): "The TL;DR is the report", and what to keep or cut. Licenses and the two files used here are in `references/original-nick/`. The shapes are my own.

Private folder: `${user_config.private_folder}`

- If that line shows a real folder that holds `<private folder>/skills/design-document/template.html`, use that template instead of the built-in one.
- If the line is empty or still shows a `${...}` placeholder, there is no private folder. Use the built-in template and don't mention it.

## Inputs
- The markdown file. If none is named, ask which.
- Who reads it. If the source does not say, assume an outside reader.
- What stays out. When the skill that made the document says a section is left out of the page, leave it out.
- The look: the built-in `template.html` (neutral) or the private one. When the user asks for a client's look, take colours and fonts from the client's `wiki/brand/visual.md` and change only the `:root` block; a value that is not written there is not guessed.

## Pass 1: structure
Read [output-design-principles.md](references/original-nick/weekly-ops-review/references/output-design-principles.md) first, for the structure only: its flags, thresholds, day counts and section list are not rules here. Then rework the content without writing anything new:

1. **Title:** the one-sentence conclusion of the whole document. A miss is called a miss.
2. **Summary**, right under the title. If only this were read, the reader would still know what happened and what to do.
   - **Good or bad.** A status label when the document judges something ("Underperformed", "On target"), then one plain sentence that says so and why it matters. A target is given in words: "14 SQLs instead of 18", never "14 against 18". A brief or a plan opens with what it wants to achieve.
   - **What to do.** The recommendation, in the same size. The main move, not how long it takes.
   - **Why.** Two or three reasons that support the recommendation, each with its number: the answer first, then what holds it up.
   - **The question**, only when the reader must answer or decide something.
   - No "what went well" line: good news is there only when it supports the recommendation. A doubt is there only when it changes the decision. The rest goes in its section.
3. **Headings:** a short, natural phrase that names the topic ("Which ads worked", "Why it missed"). Under it, one bold sentence with the conclusion. Someone who reads only the headings and the bold sentences gets the whole message. Never one word stuck in front of a sentence.
4. **Signal over noise.** Paragraphs of 3 lines at most. Cut what only shows the work; group lists of 7 or more. Reference parts (method, access list) go last, small.
5. **Never invent.** No new numbers, claims, targets or facts. Rewording, cutting, moving and grouping only. A difference worked out from two numbers in the source is allowed. A warning next to a number (low volume, provisional, incomplete) stays next to it. `[fill: ...]` placeholders stay visible as `<span class="fill">`.
6. Plain words, no hype. Explain a trade term the first time.

## Pass 2: shape
Write one line per section before building: its point, its shape. Pick the shape from what the content is:

| The content is | Shape in the template |
|---|---|
| Results against a target | Scorecards: pairs of cards, one question each |
| Items compared on several numbers | Table, best and worst numbers coloured; a bar in it for the number that matters most |
| Parts of one whole | Split bar with its legend |
| Two or three things that compete or contrast | Side-by-side cards |
| Areas or checks, each with a status | Status rows |
| Separate amounts, each with its own story | Amount rows |
| Actions of different kinds | Verb rows (Keep, Replace, Wait) |
| Things in time order | Steps |
| Questions for the reader | Numbered questions |
| The one thing to remember | Lesson line, once per page |

- Two sections in a row never share a shape. If most of the page is tables, look again.
- When no shape fits, make one from the same colours and type. When a paragraph says it best, leave the paragraph.
- Do not draw "against target" as bars: below target and above target can both be bad, and the reader cannot tell which.

**Status colours.** Green is good, yellow is too early to say or an incomplete count, red is bad, grey is average. Colour follows the source's verdict, not the direction: a cost above target is red. Always a dot and words, never colour alone, and these colours do nothing else. A label judges the point its section makes: a card about a budget problem does not open with a green label. In a change column the source does not judge, a change of 10% or more gets a colour; under 10%, and numbers with no better direction (spend), stay plain.

## Build
- Copy the template. Keep its `<style>`; delete the shapes the content does not need from the body, and the comment at the top.
- Inside a split bar write the percentage only; the names go in the legend, or a phone cuts them.
- One file, no scripts, nothing loaded from another site unless the template does it, no images unless the source has them. No footer, source path or tool credit on the page.
- Save next to the source, same name, `.html`. A file of that name already there: write `-v2`. Never edit the source markdown.

## Check it
1. Take pictures on desktop (1280 wide) and phone (375 wide), and save the page as PDF, with whatever browser tool there is. With none, say which of these were not looked at.
2. From the pictures: does the verdict land first? Is every good and bad obvious? Does any section look like the one before it? Any text touching, cut or wrapped badly? Does a PDF page start with a leftover row or line? Shorten the text above it or narrow the first column (`--key`).
3. Check every number on the page against the source, and what it measures: a share of spend is not a share of clicks.
4. When the page leaves the user (client, agency, public), flag anything this reader should not see: another client's or an employer's name or data, internal notes, account IDs, file paths. [redaction-rules.md](references/original-nick/paid-channel-recap/references/redaction-rules.md) lists more for a page that goes outside the account; a client reading their own results keeps their own spend. Flag, and let the user decide.

## The second pair of eyes
Before the user sees the page, start the paid-os:checker agent on the saved `.html`. Give it:
- the page's path, this SKILL.md and the client folder, when there is one
- the source markdown: it holds every number, and there is no script to run
- who reads it, what the source's skill says to leave out, and `${CLAUDE_PLUGIN_ROOT}/glossary.md`

Ask it to check every number and its period, every status colour against the source's verdict, anything added that the source does not say, and anything left out that changes the meaning.

Fix every "wrong" and "no evidence" it returns, on the page only; when the fault is in the source, say so and leave the source alone. Look at the page again where a fix changed the layout.

## Give it to the user
- Give the path of the page and the source, the checker's list and what you fixed.
- List what the structure pass moved, cut, regrouped or retitled, so they can see nothing was lost.
- Offer to publish it as a private page in one line. **Publish or send nothing before a yes**; if nobody can answer, there is no yes.

## Sources
- Nick Christensen (MIT): the report pattern, above.
- My own method: the shapes, the status colours and the checks.
