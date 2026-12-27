---
name: build-brand-brain
description: Builds or updates a client's four brand files (icp.md, positioning-messaging.md, voice-guide.md, vocabulary.md) in wiki/brand/, in three steps - who buys, what we say, how we sound. Use when a client has no wiki/brand/ yet, when someone says "build the brand brain", "ICP for <client>", "positioning for <client>", "voice guide", or when copy for a client reads generic.
---

# build-brand-brain

Run once per client, before the first campaign. Every skill that writes a brief, an ad or a page reads these four files.

`wiki/brand/` says who buys and what to say to them. `wiki/context.md` says how the accounts run and what to hit.

## Your own method
Private folder: `${user_config.private_folder}`

- If that line shows a real folder and `<private folder>/skills/build-brand-brain/own-method.md` exists, read it and use the method it names for each step, instead of the one named here. Its file paths start in its own folder.
- If the line is empty, still shows a `${...}` placeholder, or the file is not there, use the methods below and don't mention it.
- Everything else on this page holds either way: the four files, the rules, the stop after each step and the check.
- Never write the private folder's path or file names in a client's files.

## Read first
- `clients/<company>/wiki/context.md`. What is already there is an answer, not a question. Ask only for what is missing.
- `clients/<company>/raw/voc/` (customer list, reviews, calls, tickets), `raw/strategy/` and `raw/brand/`, if they exist.
- The references each step names, in full. They are the authors' own files, unedited, so ignore the file paths and the commands inside them. The files below are the only output.

## Rules for all three steps
- Nothing is invented. A number, a customer or a quote comes from a file or from the user, with its source next to it.
- A reasonable reading of the data that nobody said is marked (inferred). No signal at all: leave the line blank.
- Customer words stay exactly as written. They come only from customers, never from the company's own pages.
- Stop after each step, show the file in short, and wait for a yes before the next one.

## Step 1: who buys
Method: `references/original-nick/icp-synthesis.md` (Nick Christensen).

Writes `wiki/brand/icp.md`:
- **Best customer**: the job, the company and the reason they keep buying, from the top 10% by revenue.
- **Other segments**: who they are and how they differ from the best customer.
- **Not for**: who buys and leaves, or never should have bought.
- **Pains and what they want**: each with its source.
- **Their words**: verbatim quotes, each with its source.
- **To check**: what the data could not answer, and what would answer it.

**No customer data?** Write it from context.md and the user's answers, mark every line (inferred), and open the file with: "The buyer below is a guess. No customer data yet."

## Step 2: what we say
Method: `references/original-corey/product-marketing.md` (Corey Haines), sections 1, 3 to 8 and 11. Customers and their words come from step 1, voice comes in step 3, and goals and ads live in context.md, so skip those sections.

Writes `wiki/brand/positioning-messaging.md`:
- **What it is**: one line, and the category buyers would search for.
- **Who decides**: each person in the purchase and what they care about (B2B).
- **The problem**: what it costs them today, and why the current way falls short.
- **What they compare us with**: a direct competitor, another kind of tool, doing nothing. Where each one falls short.
- **Why us**: what we do that those cannot, and what the buyer gets from it.
- **Key message**: one sentence, the main reason to buy, in the buyer's terms. Every ad must fit under it.
- **Supporting messages**: three at most, each with its proof, or marked "no proof yet".
- **Objections**: the top three, with an honest answer.
- **Why they switch, why they wait**: what pushes them, pulls them, holds them back and worries them.

The key message is our own addition. The source has value themes but no single main message.

## Step 3: how we sound
Method: `references/original-corey/brand-voice.md` for the profile, `references/original-nick/voice-rules.md` for the writing rules.

Ask for 10 to 20 pieces of the company's own writing, best performers first. With fewer, use what there is and say how many.

Writes two files:
- `wiki/brand/voice-guide.md`: 3 to 5 traits (what it means, what it does not mean, a real line), the tone for ads and for landing pages, then the writing rules. When a client's own voice breaks a writing rule on purpose, the client wins and the file says so.
- `wiki/brand/vocabulary.md`: terms we own, customer words, words we never use (with the reason), category words to avoid.

**No samples?** Write only the writing rules, and say at the top that the traits are missing.

## Check before showing each file
- Does every number, customer and quote have a source?
- Is every guess marked (inferred)?
- Could a competitor put its name on the key message without changing it? If yes, rewrite it, or say that we have no real difference yet.
- Do the four files agree on who the buyer is?

## After
One line in the client's `log.md`: the date, the step, the file. Update a file when new customer data arrives or a campaign result contradicts it, and say what changed.

## Sources
- Nick Christensen, ship-icp-ads-automate-monitoring (MIT): steps 1 and 3.
- Corey Haines, marketingskills (MIT): steps 2 and 3. His voice reference credits Wispr Flow's brand-voice skill (MIT).
- Ours: the four-file layout, the key message line and the check.
