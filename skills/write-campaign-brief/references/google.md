# Google Search: rules for the brief

Read with `google-architecture.md` (which campaigns should exist) and `${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/google-search-playbook.md` (Corey Haines). Also read the newest search terms file in `projects/optimise/`.

## Setup tables
| Theme | Daily budget | Bid strategy now | Moves to the next when |
|---|---|---|---|

| Ad group | Intent | Keywords, match types | Landing page |
|---|---|---|---|

## Rules
- **Pick the theme in order**: brand, non-brand high intent, competitor, then the rest. Open the next only when the one before brings pipeline.
- **One campaign, one theme, its own budget.** Brand never shares either.
- **Fix the bigger loss.** When ads lose more to rank than to budget, the brief fixes the landing page or the ad groups. It does not just add budget.
- **Business result.** SQLs in the CRM on the campaign's UTM. The leading KPI is one lead action from the channel file, never Google's Conversions column.
- **Match types.** Start on phrase and exact. Broad only with 30+ lead conversions a month, automated bidding and a tight negative list.
- **Bidding by lead conversions a month.** 0 to 15: Maximize conversions without a target, or manual cost per click. 15 to 30: Maximize conversions. 30 and stable: a target cost per conversion near the last 30 days. With real values, follow section 4 of the signals playbook.
- **Signal.** Under 15 lead conversions a month, say so. Then fix it in this order: fewer ad groups, more budget, an earlier lead action. Demo clicks are the last resort, as the signals playbook says.
- **Settings.** Location on Presence. Search Partners and Display off. Starting negatives: Corey's starter lists, the brand outside brand campaigns, and the newest search terms for the theme.
- **Tracking.** If Google counts anything that is not a lead, fixing it is a launch-day task. The campaign does not launch on that count.
- **When we act.** Read it daily from day 2. Fix what is broken the same day, and act on one bad week: find the cause, then recommend the smallest fix. Thresholds are recommendations, with the count behind them. After a bid target change, expect 1 to 2 unstable weeks (Corey): say so, and keep reading.
