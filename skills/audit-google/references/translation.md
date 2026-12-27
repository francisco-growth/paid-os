# audit-google - translation list

Each source's own term, then the paid-os term this tool uses. Rebecca's original is whole in `original-rebecca/google-ads/`; Corey's files sit in advise-ads.

## Our own terms
- campaign theme: brand, non-brand or competitor (nonbrand in campaign names and the script). Read from the client's answer in `campaign_themes`, else from the naming convention's theme field. Never guessed: a campaign in neither is unlabelled, and we ask.
- spend by theme: each theme's share of Search spend
- visibility: impression share, lost to rank, lost to budget, top share. Always weighted by eligible impressions (impressions / impression share), never a plain average.
- the bigger loss: rank or budget, whichever takes more
- landing pages: the final URL without the query string
- location: the location export
- outside benchmarks: kept in your own private folder if you have them. They set no status.

## Rebecca Rae Barton (google-ads, CHECKS.md)
- Checks G-CT1 to G-SE18, 74 -> checks T, B, V, K, L, 24 (only what exports can judge; the rest listed once as unknown)
- Pass / Warning / Fail -> pass / warn / fail (plus unknown and not_applicable, Corey)
- Macro vs micro conversion separation (G-CT6) -> T1 counted actions are leads
- Enhanced conversions (G-CT2) -> T5
- Conversion window, attribution model (G-CT5, G-CT7) -> T6
- Consent Mode v2 (G-CT4) -> T7
- Expected CTR, ad relevance, landing page experience, top keyword scores (G-KW3 to G-KW6) -> K1 why ads rank low
- Irrelevant search term spend (G-WS4) -> K4 wrong-intent search cost
- Search term visibility (G-WS7) -> K5 clicks disclosed
- Zero-conversion keywords (G-WS8) -> K6
- Brand vs non-brand separation (G-ST5) -> covered by campaign theme (B1)
- Geographic targeting method "People in" (G-ST11) -> L3 location option Presence
- Network settings (G-ST12) -> L3
- RSA Ad Strength (G-AD4) -> L4 ad strength
- Landing page relevance (G-SE11) -> L2 landing page message match
- Quick Win -> ease: quick
- Weight / severity scores -> not used (impact and ease tags instead, like audit-meta)

## Corey Haines (advise-ads references)
- Pass / Fail / Unknown / Not applicable -> same
- evidence coverage, health -> evidence coverage, scorecard
- Graded / Provisional / Insufficient evidence -> graded / provisional / no score shown
- disclosed clicks / total clicks -> clicks disclosed of total clicks
- "Conversions is several things in one column" -> counted conversions against lead conversions
- Bidding by conversion volume -> bid strategy against volume (K3)
- Broad only after 30+ conversions a month, smart bidding and a tight negative list -> K2, warn otherwise at any share of spend
- Offline conversions -> CRM outcomes sent back to Google (T4)
- independent budget -> independent budgets (B3)

## Google's own export words (kept as Google writes them, so the files read)
- Search impr. share, Search lost IS (rank), Search lost IS (budget), Search top IS, Include in conversions, All conv., Quality Score, Landing page exp., Exp. CTR, Ad relevance, Ad strength, Final URL, Presence
