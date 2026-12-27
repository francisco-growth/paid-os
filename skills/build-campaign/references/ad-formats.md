# Ad formats: limits, and what makes an ad sound written by a machine

Read by build-campaign and build-write-creative before any ad is written. Limits are Nick Christensen's list (`original-nick/ad-creative/platform-character-limits.md`, MIT); platforms change them, so the preview in the ad tool decides.

## Limits
| Channel | Field | Characters |
|---|---|---|
| Meta | Primary text | 2,200, only about the first 125 show on a phone |
| Meta | Headline | 40 |
| Meta | Description | 30 |
| Google Search | Headline, 15 per ad | 30 |
| Google Search | Description, 4 per ad | 90 |
| Google Search | Path, up to 2 | 15 each |
| Google Search | Sitelink, its 2 descriptions, callout | 25, 35 each, 25 |
| LinkedIn | Intro text | 600, cut at about 150 |
| LinkedIn | Headline | 70 |
| LinkedIn | Description | 100 |

Count with a script or a short Python command, never by eye. Over the limit means rewrite it.

## The Meta upload file
`meta-bulk-upload.csv`, one row per ad, columns from Nick's template: Campaign Name, Ad Set Name, Ad Name, Headline, Primary Text, Description, Display URL, Website URL, Call to Action, Image File Name, Video File Name.
- The Website URL carries the tracking from the channel file, with utm_content = the ad name.
- File names stay empty until the files exist. Never invent one.
- Not proven on a real import. Before the first one, export a template from Ads Manager and rename the columns to match. Say this every time, until an import has worked.

## Lines a reader spots as written by a machine
From Corey Haines' ad-creative (MIT), shortened. Check the whole set, because one habit repeats across ads.
- "It's not X, it's Y." Say Y, with the reason.
- "No X, no Y, no Z." Keep the one that matters.
- "The result? Faster closes." Say it as one sentence.
- Stock phrases: "say goodbye to", "take it to the next level", "here's the thing".
- A button text that names nothing: "Get started today". Name the action and what they get.
- Every ad opening with the same sentence shape.
