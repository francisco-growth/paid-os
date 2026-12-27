# LinkedIn: rules for the brief

Read with `linkedin-execution.md` and, in `${CLAUDE_PLUGIN_ROOT}/skills/audit-linkedin/references/original-falco/linkedin-ads/knowledge-base/`, `launch-checklist.md` and `audience-sizing.md` (Ivan Falco). Names here are campaign > ad set > ad.

## Setup tables
| Ad set | Objective | Daily budget | Bidding, and when it changes | Format, number of ads | Expected cost per result (source) |
|---|---|---|---|---|---|

| Who we want, in plain words | Include in LinkedIn | Leave out in LinkedIn | Size LinkedIn shows |
|---|---|---|---|

## Rules
- **Pick from the last read**: what holds the account back, and which open fix this campaign carries.
- **Demo asks belong to people who already know us.** A cold demo campaign is a test against that rule, and the brief says so.
- **One objective per campaign**, from the table in `linkedin-execution.md`. Website conversions needs a conversion that fires on the real completion.
- **Business result.** SQLs in the CRM on the campaign's UTM. LinkedIn's own count is the leading KPI, with CRM leads next to it.
- **Audience.** For cold: job function, seniority and company size, or job titles, never both. Under 15,000 people is too small, under 50,000 is a warning. Write the size LinkedIn shows, or "to read at build". Audience Expansion and Audience Network off. No age, gender or language.
- **Leave out**: customers, employees, competitors, Unpaid, Training and Entry seniority, and for cold also website visitors.
- **Signal.** At least 10 results a week per ad set (Falco): daily budget = expected cost per result x 10 / 7. Under that, say so. Then fix it in this order: fewer ad sets, more budget, an objective with more volume.
- **Bidding.** Automated in week 1, then manual cost per click 20% under week 1's average. Small audiences stay automated.
- **Ads.** Four per ad set, even rotation for 7 to 10 days, then automatic.
- **Stop on cost per result, scale on cost per SQL in the CRM.** Read it daily from day 2. Fix what is broken the same day, and act on one bad week: find the cause, then recommend the smallest fix. Thresholds are recommendations, with the count behind them.
- **Form leads.** If they do not reach the CRM, the fix is a launch-day task. A campaign judged on SQLs does not launch on a broken sync.
