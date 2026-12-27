# mine-search-terms - translation list

Each source's own term, then the paid-os term this tool uses. The originals stay unchanged in `original-nick/` and `original-rebecca/`; Corey's files sit in advise-ads.

## Nick Christensen (google-ads-manager, google-ads-agent-playbook)
- search term mining -> mine search terms (the tool's name)
- negative candidates -> new negatives
- new exact-match candidates -> new keywords (winners), exact or phrase
- cluster by n-gram -> word table (words and two-word phrases)
- change proposal -> the read plus the upload file, a draft the user applies
- stop-loss (search query: 20 to 30 clicks with no conversion) -> waste rule (Rebecca's minimum clicks are used instead: 25 non-brand, 50 brand)
- account config -> channel file (`wiki/google.md`)
- "high-spend / low-conversion" -> waste, only when all four conditions hold

## Rebecca Rae Barton (wasted-spend-finder)
- wasted spend / waste -> waste (data rule only; wrong intent is its own kind)
- waste threshold = Average CPA x Multiplier -> waste bar = cost per lead action x multiplier
- Average CPA -> cost per lead action (lead actions only, from the conversion actions export; page views left out)
- minimum click threshold -> minimum clicks
- Search (branded) / Search (non-brand) -> brand / non-brand (competitor uses the non-brand row)
- negative keyword categorization, themes -> themes
- exclusion lists, negative-keywords.csv -> upload file (`search-terms-<pull date>-upload.csv`)
- job/career searches, free/cheap intent, informational intent, irrelevant modifiers -> wrong intent (themes: jobs and careers, free tools and do it yourself, students and learning, personal money)
- "cross-check that exclusions do not remove converting terms" -> Checks (pass 2)
- conversion rate minimums -> not used (the break-even rate replaces them)

## Corey Haines (reading-google-ads-data.md, google-search-playbook.md, in advise-ads)
- disclosed clicks / total clicks / withheld -> clicks disclosed of total clicks, share disclosed
- break-even CVR = CPC / target CPA -> break-even conversion rate = cost per click / target cost per lead (no target: the campaign's own cost per lead, labelled fallback)
- "isn't failing, it's unmeasured" -> unmeasured
- waste / winners / drift -> waste, winners, drift (same words)
- "One conversion on one click is noise" -> converted once (noise, watch); winners need 2+
- "Conversions is several things in one column" -> lead actions vs counted conversions; "conversions include non-lead actions"

## Google's own export words (kept as Google writes them, so the files read)
- Search term, Match type, Added/Excluded, Impr., Cost / conv., Include in conversions, close variant
