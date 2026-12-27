---
name: build-write-creative
description: "Writes finished ads for Meta, LinkedIn and Google Search: the ads of an approved creative brief, new versions of a running ad, headlines, hooks, video scripts, static ideas in volume. Every claim carries its source. A second agent checks it, then it stops for approval. Use when someone says \"write the ads\", \"make the ads from the brief\", \"ad copy\", \"headlines\", \"RSA headlines\", \"new versions of this ad\", \"hooks\", \"static ads\", \"UGC script\", \"video ad\", \"which ad format\" or \"review page\". What to make and how many: brief-creative. A whole new campaign: build-campaign."
---

# build-write-creative

The brief says what to make. This writes it, ready for the creative team and the upload.

## Your own versions
Private folder: `${user_config.private_folder}`

- If that line shows a real folder, look there first for each file this skill opens from its own `references/`: same path, `<private folder>/skills/build-write-creative/references/<file name>`. If the file is there, use it instead of the built-in one.
- If the line is empty or still shows a `${...}` placeholder, there is no private folder. Use the built-in files and don't mention it.

## Pick the job
| What you have | What you do |
|---|---|
| A creative brief | It must say `status: approved`, with a name and a date. If not, stop and say so. Never approve it yourself. Write every row, in the brief's order, nothing more |
| A result, or an ad to improve | Take what won and what lost from the newest creative read or the export. Change one thing per new version and keep the rest. A whole new batch goes to brief-creative first |
| Neither: a few ads or headlines from scratch | 3 concepts, one ad each, or the number the user asks for. Write Nick Christensen's five lines above each ad: goal, audience, the line that will not change, mood, limits |
| A big batch of statics (20 or more) | Needs customer words in `raw/voc/` or winning ads in `raw/campaigns/`. With neither, stop and ask for them |

A new campaign is build-campaign's job: it writes its own ads.

## Read first
- `${CLAUDE_PLUGIN_ROOT}/glossary.md`: format, style, concept, iteration, hook, challenger
- `references/creative-rules.md`: what each part of an ad is for, sizes, safe zones
- `${CLAUDE_PLUGIN_ROOT}/skills/build-campaign/references/ad-formats.md`: limits, the Meta upload file, lines that sound written by a machine
- `${CLAUDE_PLUGIN_ROOT}/skills/build-campaign/references/ad-copy.md`: the scores
- `clients/<company>/wiki/context.md`, `wiki/<channel>.md` and every file in `wiki/brand/`. No context.md: run update-client-context first
- the creative brief, the read it names, the campaign's `brief.md` if there is one
- `raw/creative/creative-tracker.csv`: what each old ad looks like

Then only what the job needs:

| The job | File |
|---|---|
| Any hook, or finding the weak part of an ad | `references/hook-system.md` |
| A static | `references/static-ad-templates.md`. When the words are the picture: `references/awareness-headlines.md` |
| A vertical video or a creator script | `references/short-form-video-specs.md` |
| A video with no person in it | `references/motion-video-ads.md` |
| A fake chat, note or AI answer on screen | `references/imessage-video-ads.md`. It copies another company's app: only on the user's yes |
| Which format to choose | `references/meta-creative-formats.md` |
| Making the image or video with AI tools | `references/generative-tools.md` |
| Planning a month or a quarter of creative | `references/creative-roadmap.md` |
| Google Search headlines and descriptions | `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/rsa-output-spec.md` (skip its medical part) |

## What an ad may say
This holds for every word a viewer reads or hears, and for the scene and the script.

1. **What the product does** needs a line in `context.md`, `wiki/brand/` or the campaign's `brief.md` that says it. An old ad, the Creative Tracker, a creative read, a results file and the creative brief are not sources: they may repeat a line nobody checked.
   - No line there: write the ad without that claim, and list it under "To confirm", with where it came from.
   - A line marked (inferred) or hypothesis may be used. List it once under "To confirm" too.
   - Keep to what the line says. "Set card limits before the money is spent" does not say that a card can be frozen, or that it takes one tap.
2. **Numbers, customers and quotes** need a source in the same files, or in `raw/voc/`. None there means none in the ad. A time or a speed is a number too: "in days", "in a tap", "a 20-minute demo".
3. **No company, brand or app name** except the client's own, in the copy, the picture, the scene, the script and the ad name. Everyday tools count: write "team chat", "spreadsheet", "email". A name goes in only when `context.md` or the brand files allow it for ads.
4. **The brief breaks one of these rules:** keep the row, its concept and its number, write the closest version that is allowed, and say what you changed under "Changed from the brief". The brief itself stays as it is.
5. **No customer words anywhere:** write from the brand files and say so once. Never invent a quote.

## Write each ad
1. **One idea.** One problem, one outcome. The picture shows it, the text says why it matters. The same idea in both is right. The same words in both are a wasted line.
2. **Hook.** It names the role, the moment or the problem. In a video, write all three parts: what we see, what we hear, what is on screen.
3. **Intro text.** The first line names the problem, the moment or the gain, and makes sense with no picture. "Swipe to see", "this is a" and "see how" are not first lines.
4. **Headline.** What gets better for the reader, or what the click gives. "A demo of <product>" says neither.
5. **What changes.** An iteration keeps its concept and style and changes what the row says. A challenger looks different at first glance.
6. **Copy per ad** as the brief says. Without a brief: 1 intro text and 1 headline, so the test is the picture.
7. **Offer, button and page** from the brief. The ad promises what the page gives.
8. **Voice** from `voice-guide.md` and `vocabulary.md`. Without them, `${CLAUDE_PLUGIN_ROOT}/skills/build-campaign/references/voice-rules.md`.
9. **Read the set together.** No two ads open with the same sentence shape. No two headlines say the same thing.
10. **Score** each ad with `ad-copy.md`: 1 to 5 on the customer's words, the outcome and the voice. Under 4: rewrite it. With no customer words, score the first one on plain buyer language and mark it "no customer words".
11. **Count** every text with a short Python command, never by eye. If you can't run one, write "not counted" and never a number.

## Save
`clients/<company>/projects/campaigns/<campaign>/creative-copy-<date>.md`, with the brief's date, or today's without a brief. If the file exists, write `-v2` and say what differs.

```markdown
---
type: creative-copy
campaign: <name>
channel: <meta, linkedin or google>
brief: <path, or "none">
status: draft
approved_by:
approved_on:
---

# Ads - <campaign> - <date>
<One line: how many ads, of what kind, and what the reader has to decide.>

## To confirm
<Claims left out, and (inferred) lines used: the line, where it came from, the ads it touches, who can confirm it.>

## Changed from the brief
<Row, what the brief asked, what the ad does, why. Or "nothing".>

## Ad <row>: [ID]_<format>_<style>_<concept>_<iteration>_<hook>
- **Picture:** <the scene, enough for a designer to start. Sizes from the brief>
- **On the picture:** <the few words on it; per card for a carousel, per page for a document, seconds with picture, voice and on-screen text for a video>
- **Intro text (<count>):**
- **Headline (<count>):**
- **Button and page:**
- **Backed by:** <each thing the ad says about the product, with the file and the line that says it. "Says nothing about the product" when that is true>
- **Scores:** words <n>, outcome <n>, voice <n>
```

- The name follows the channel file's rule. `[ID]` stays until the Creative Tracker gives the number. Never invent one.
- **Google Search:** the ad group, 15 headlines, 4 descriptions and paths with counts, in place of the picture lines. Each headline works alone and next to any other.
- **Meta:** also write `meta-bulk-upload-<date>.csv`, one row per ad, as `ad-formats.md` sets out. Text and links match the copy file. `[ID]` is in Ad Name and in utm_content: say that both are filled before the import. Never touch an upload file that is already there.
- **A big batch:** a folder `creative-<date>/` with `INDEX.md` (each idea, its template and its source) and one file per idea.

## The second pair of eyes
Before the user sees the ads, start the paid-os:checker agent. This skill has no script, so there is no command to give. Give it:
- the files to check, by path: the copy file, and the upload file when there is one
- this SKILL.md and the client folder
- the files that hold the facts, by path: `context.md`, the channel file, each brand file, the campaign's `brief.md` if there is one. These are the only sources for a claim
- the files that show what was asked, by path: the creative brief, the read, the Creative Tracker. They are not sources for a claim
- the rules: `references/creative-rules.md`, `ad-formats.md`, `ad-copy.md`, `voice-rules.md` and `${CLAUDE_PLUGIN_ROOT}/glossary.md`
- the job it has to do ad by ad, and return as a table with one line per ad:
  - **Claims.** Copy out everything the ad says or shows the product doing, picture, script and alt words included. Next to each, the sentence in the fact files that says it, quoted. No sentence, or a sentence that says less: "no evidence", even when an old ad or the brief says it
  - **Names.** Every company, brand or app named or shown, everyday tools and the ad name included. Any that is not the client's own is "wrong", unless a fact file allows it for ads
- eight more things to look for:
  - a number, a speed or a time with no source
  - a brief row that is missing, added or changed with no line under "Changed from the brief"
  - an iteration written as a challenger or the other way round, against the glossary
  - a text over its limit, or a count that is wrong
  - a picture that breaks a size or safe zone rule. Take every size and margin number in each ad's picture line, ad by ad, and compare it with `creative-rules.md` and the brief: one ad being right says nothing about the next
  - an ad that repeats the same words in two places. The same idea in the picture and in the text is not a mistake
  - an intro whose first line says nothing without the picture, or a headline that only names the demo
  - text, link, button or name that differs between the copy file and the upload file

Don't tell it which lines you doubt. Fix every "wrong" and "no evidence" it returns, in every file that holds the line, and count again. A fix never empties the ad: when a claim has to go, go back to the problem in the brand files, and the new line still follows steps 1 to 4 and scores 4 or more. A mistake in the brief is not yours to fix: show it to the user.

## Stop
- One line in the client's `log.md`.
- Show the ads in short, what is under "To confirm" and "Changed from the brief", and the checker's list with what you fixed.
- Offer the review page in one line: "Want a page where the client can see and pick the ads?" (`references/creative-review-page.md`). Make or publish no page before a yes.
- The ads are a draft until a named person says yes. Then: `status: approved`, their name and the date.

## Rules
- Nothing is created or changed in an ad account from here.
- No launch date, no budget and no ad to pause.
- Examples inside the references belong to other companies and are often made up. Never use their claims or numbers for this client.
- An ad is judged by the campaign's own "When we act" lines, never by a fixed number of days or impressions.

## Sources
- Corey Haines, marketingskills (MIT): the reference files, one adapted copy each. License in `references/original-corey/`. Each file names the people he learned from.
- Nick Christensen, ad-creative (MIT): the five lines, the limits and the Meta upload columns. License in `${CLAUDE_PLUGIN_ROOT}/skills/build-campaign/references/original-nick/ad-creative/`.
- Ours: what an ad may say, one ad per brief row, and the check.
