# decide-weekly-changes - their words and ours

Source term -> paid-os term. Sources: Nick Christensen's google-ads-agent-playbook and google-ads-manager (MIT), Corey Haines' google-search-playbook (MIT, in advise-ads).

## Nick
- profit-to-spend ratio (north star) -> cost per SQL by campaign theme, from the CRM. B2B SaaS has no profit per click inside the window; the SQL is the nearest number the CRM holds.
- circuit breaker -> safety stop
- PUSH / SCALE / TEST / PAUSE tiers -> scale / hold / test / cut, written as the read's calls (HOLD, FIX, TEST, INVESTIGATE) plus the change
- budget reallocation within the existing account total -> budget inside the Google total
- change proposal (template) -> Changes (drafts) in the decisions file
- "What's NOT changing (and why)" -> Left alone
- conversions -> lead actions (google.md lead_actions); Google's Conversions column only in the tracking line
- tROAS -> not used (no revenue values flow back); target CPA is the last bid step
- incrementality caveat on repeat-heavy campaigns -> brand is reported apart and never sets the call
- Monday memo -> the decisions file
- "$500+ in a day with zero conversions" -> not used: an ecommerce dollar bar. A campaign rule in the brief does this job.

## Corey
- conversions per month (campaign) -> lead actions in the last 30 days, per campaign, from a report_google custom run
- Target CPA set at or slightly above trailing 30-day actual -> the same, on cost per lead action
- tCPA moves in ±10-15% steps, wait 1-2 weeks -> 10-15% a step; the one to two weeks is when the step is usually readable, not a fixed wait here
- weekly scorecard -> the report-google weekly read
- Search Lost IS (budget) vs Lost IS (rank) -> lost to budget against lost to rank (visibility, glossary)
